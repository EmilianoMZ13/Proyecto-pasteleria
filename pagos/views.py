from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.http import JsonResponse, HttpResponse
from django.urls import reverse
from pedidos.models import Pedido
from .models import Pago
import json
from datetime import datetime


@login_required
def seleccionar_metodo(request, pedido_id):
	pedido = get_object_or_404(Pedido, pk=pedido_id, cliente__usuario=request.user)

	if request.method == 'POST':
		metodo = request.POST.get('metodo')
		if metodo not in dict(Pago.METODOS_PAGO):
			return render(request, 'pagos/seleccionar_metodo.html', {'pedido': pedido, 'error': 'Método de pago inválido.'})

		pago, created = Pago.objects.get_or_create(
			pedido=pedido,
			defaults={
				'metodo_pago': metodo,
				'monto': pedido.total,
				'estado': 'pendiente'
			}
		)
		if not created:
			pago.metodo_pago = metodo
			pago.save()

		return redirect(reverse('pagos:procesar_pago', args=[pedido.id]))

	return render(request, 'pagos/seleccionar_metodo.html', {'pedido': pedido})


@login_required
def procesar_pago(request, pedido_id):
	pedido = get_object_or_404(Pedido, pk=pedido_id, cliente__usuario=request.user)
	pago = get_object_or_404(Pago, pedido=pedido)

	if request.method == 'POST':
		pago.estado = 'completado'
		pago.fecha_pago = timezone.now()
		pago.referencia = f"TXN-{pedido.numero_pedido}-{datetime.now().strftime('%Y%m%d%H%M%S')}"
		pago.save()

		pedido.estado = 'confirmado'
		pedido.save()

		return redirect(reverse('pagos:confirmacion_pago', args=[pedido.id]))

	return render(request, 'pagos/procesar_pago.html', {'pedido': pedido, 'pago': pago})


@login_required
def confirmacion_pago(request, pedido_id):
	pedido = get_object_or_404(Pedido, pk=pedido_id, cliente__usuario=request.user)
	pago = None
	try:
		pago = Pago.objects.get(pedido=pedido)
	except Pago.DoesNotExist:
		pass

	return render(request, 'pagos/confirmacion.html', {'pedido': pedido, 'pago': pago})


@login_required
def descargar_comprobante(request, pedido_id):
	pedido = get_object_or_404(Pedido, pk=pedido_id, cliente__usuario=request.user)
	pago = None
	try:
		pago = Pago.objects.get(pedido=pedido)
	except Pago.DoesNotExist:
		return HttpResponse("No hay registro de pago para este pedido.", status=404)

	context = {
		'pedido': pedido,
		'pago': pago,
		'items': pedido.items.all(),
		'fecha_comprobante': datetime.now(),
	}

	if request.headers.get('Accept') == 'application/json':
		return JsonResponse({
			'numero_pedido': pedido.numero_pedido,
			'numero_transaccion': pago.referencia,
			'fecha_pago': pago.fecha_pago.isoformat() if pago.fecha_pago else None,
			'metodo_pago': pago.get_metodo_pago_display(),
			'monto_total': float(pedido.total),
			'estado': pago.get_estado_display(),
		})

	format_type = request.GET.get('format', 'html')
	if format_type == 'pdf':
		try:
			from reportlab.lib.pagesizes import letter
			from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
			from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
			from reportlab.lib.units import inch
			from reportlab.lib import colors
			from io import BytesIO

			buffer = BytesIO()
			doc = SimpleDocTemplate(buffer, pagesize=letter)
			elements = []
			styles = getSampleStyleSheet()

			title_style = ParagraphStyle(
				'CustomTitle',
				parent=styles['Heading1'],
				fontSize=16,
				textColor=colors.HexColor('#2c3e50'),
				spaceAfter=10,
				alignment=1  # center
			)
			elements.append(Paragraph("COMPROBANTE DE PAGO", title_style))
			elements.append(Spacer(1, 0.2*inch))

			data = [
				['Número de Pedido:', pedido.numero_pedido],
				['Número de Transacción:', pago.referencia],
				['Fecha de Pago:', pago.fecha_pago.strftime('%d/%m/%Y %H:%M') if pago.fecha_pago else 'N/A'],
				['Método de Pago:', pago.get_metodo_pago_display()],
				['Estado:', pago.get_estado_display()],
			]
			
			info_table = Table(data, colWidths=[2.5*inch, 4*inch])
			info_table.setStyle(TableStyle([
				('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#ecf0f1')),
				('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
				('ALIGN', (0, 0), (-1, -1), 'LEFT'),
				('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
				('FONTSIZE', (0, 0), (-1, -1), 10),
				('BOTTOMPADDING', (0, 0), (-1, -1), 12),
				('GRID', (0, 0), (-1, -1), 1, colors.grey),
			]))
			elements.append(info_table)
			elements.append(Spacer(1, 0.3*inch))

			items_data = [['Producto', 'Cantidad', 'Precio Unit.', 'Subtotal']]
			for item in pedido.items.all():
				items_data.append([
					item.pastel.nombre,
					str(item.cantidad),
					f"${item.precio_unitario}",
					f"${item.subtotal}"
				])
			items_data.append(['', '', 'TOTAL:', f"${pedido.total}"])

			items_table = Table(items_data, colWidths=[2.5*inch, 1*inch, 1.5*inch, 1.5*inch])
			items_table.setStyle(TableStyle([
				('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
				('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
				('ALIGN', (0, 0), (-1, -1), 'CENTER'),
				('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
				('FONTSIZE', (0, 0), (-1, 0), 11),
				('BOTTOMPADDING', (0, 0), (-1, 0), 12),
				('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#ecf0f1')),
				('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
				('GRID', (0, 0), (-1, -1), 1, colors.black),
			]))
			elements.append(items_table)

			doc.build(elements)
			buffer.seek(0)

			response = HttpResponse(buffer.getvalue(), content_type='application/pdf')
			response['Content-Disposition'] = f'attachment; filename="comprobante_{pedido.numero_pedido}.pdf"'
			return response

		except ImportError:
			return HttpResponse("PDF no disponible. Por favor, descargar en formato HTML.", status=400)

	return render(request, 'pagos/comprobante.html', context)
