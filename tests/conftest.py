"""Shared test fixtures for xfep-pdf."""

from datetime import date
from decimal import Decimal

import pytest

from xfep.models import (
    Boleta,
    Client,
    Company,
    CreditNote,
    DebitNote,
    Detalle,
    DispatchGuide,
    Invoice,
)
from xfep.models.dispatch import DetalleGRE, DireccionGRE
from xfep.models.enums import (
    FormaPago,
    Moneda,
    MotivoNC,
    MotivoND,
    TipoAfectacionIGV,
    TipoDocIdentidad,
    TipoDocumento,
    TipoOperacion,
    UnidadMedida,
)


@pytest.fixture
def company() -> Company:
    return Company(
        ruc="20123456789",
        razon_social="Empresa Demo S.A.C.",
        nombre_comercial="Demo SAC",
        direccion="Av. Javier Prado 1234",
        ubigeo="150101",
        distrito="Lima",
        provincia="Lima",
        departamento="Lima",
        email="info@demo.com",
        telefono="01-2345678",
    )


@pytest.fixture
def client() -> Client:
    return Client(
        tipo_documento=TipoDocIdentidad.RUC,
        numero_documento="20987654321",
        razon_social="Cliente Test E.I.R.L.",
        direccion="Jr. Test 567, Miraflores",
    )


@pytest.fixture
def detalles() -> list[Detalle]:
    return [
        Detalle(
            codigo="PROD001",
            descripcion="Producto de prueba",
            unidad=UnidadMedida.UNIDAD,
            cantidad=Decimal("2"),
            mto_precio_unitario=Decimal("118.00"),
            porcentaje_igv=Decimal("18"),
            tip_afe_igv=TipoAfectacionIGV.GRAVADO,
        ),
        Detalle(
            codigo="SERV001",
            descripcion="Servicio de consultoría",
            unidad=UnidadMedida.SERVICIO,
            cantidad=Decimal("1"),
            mto_precio_unitario=Decimal("236.00"),
            porcentaje_igv=Decimal("18"),
            tip_afe_igv=TipoAfectacionIGV.GRAVADO,
        ),
    ]


@pytest.fixture
def invoice(client: Client, detalles: list[Detalle]) -> Invoice:
    return Invoice(
        company_id=1,
        branch_id=1,
        serie="F001",
        fecha_emision=date(2024, 1, 15),
        moneda=Moneda.PEN,
        tipo_operacion=TipoOperacion.VENTA_INTERNA,
        forma_pago_tipo=FormaPago.CONTADO,
        client=client,
        detalles=detalles,
    )


@pytest.fixture
def boleta(client: Client, detalles: list[Detalle]) -> Boleta:
    boleta_client = Client(
        tipo_documento=TipoDocIdentidad.DNI,
        numero_documento="12345678",
        razon_social="Juan Pérez",
    )
    return Boleta(
        company_id=1,
        branch_id=1,
        serie="B001",
        fecha_emision=date(2024, 1, 15),
        moneda=Moneda.PEN,
        tipo_operacion=TipoOperacion.VENTA_INTERNA,
        forma_pago_tipo=FormaPago.CONTADO,
        client=boleta_client,
        detalles=detalles,
    )


@pytest.fixture
def credit_note(client: Client, detalles: list[Detalle]) -> CreditNote:
    return CreditNote(
        company_id=1,
        branch_id=1,
        serie="FF01",
        fecha_emision=date(2024, 1, 20),
        moneda=Moneda.PEN,
        tipo_operacion=TipoOperacion.VENTA_INTERNA,
        forma_pago_tipo=FormaPago.CONTADO,
        client=client,
        detalles=detalles,
        tipo_doc_afectado=TipoDocumento.FACTURA,
        num_doc_afectado="F001-00000001",
        cod_motivo=MotivoNC.ANULACION,
        des_motivo="Anulación de la operación",
    )


@pytest.fixture
def debit_note(client: Client, detalles: list[Detalle]) -> DebitNote:
    return DebitNote(
        company_id=1,
        branch_id=1,
        serie="FD01",
        fecha_emision=date(2024, 1, 20),
        moneda=Moneda.PEN,
        tipo_operacion=TipoOperacion.VENTA_INTERNA,
        forma_pago_tipo=FormaPago.CONTADO,
        client=client,
        detalles=detalles,
        tipo_doc_afectado=TipoDocumento.FACTURA,
        num_doc_afectado="F001-00000001",
        cod_motivo=MotivoND.INTERESES_MORA,
        des_motivo="Intereses por mora",
    )


@pytest.fixture
def dispatch_guide() -> DispatchGuide:
    destinatario = Client(
        tipo_documento=TipoDocIdentidad.RUC,
        numero_documento="20987654321",
        razon_social="Cliente Destino S.A.",
    )
    return DispatchGuide(
        company_id=1,
        branch_id=1,
        serie="T001",
        fecha_emision=date(2024, 1, 15),
        motivo_traslado="01",
        modalidad_transporte="02",
        peso_total=Decimal("100.00"),
        unidad_peso=UnidadMedida.KILOGRAMO,
        punto_partida=DireccionGRE(
            ubigeo="150101",
            direccion="Av. Origen 123, Lima",
        ),
        punto_llegada=DireccionGRE(
            ubigeo="150201",
            direccion="Av. Destino 456, Callao",
        ),
        destinatario=destinatario,
        detalles=[
            DetalleGRE(
                codigo="PROD001",
                descripcion="Producto para traslado",
                unidad=UnidadMedida.UNIDAD,
                cantidad=Decimal("10"),
            ),
        ],
    )
