"""Amount computation for PDF rendering.

Mirrors xfep-xml computation logic to avoid cross-package coupling.
"""

from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
from typing import Any

from xfep.models.detail import Detalle
from xfep.models.enums import TipoAfectacionIGV


_TAX_INFO: dict[str, dict[str, str]] = {
    "IGV": {"scheme_name": "IGV", "category": "Gravado"},
    "IVAP": {"scheme_name": "IVAP", "category": "IVAP"},
    "EXO": {"scheme_name": "EXO", "category": "Exonerado"},
    "INA": {"scheme_name": "INA", "category": "Inafecto"},
    "GRA": {"scheme_name": "GRA", "category": "Gratuito"},
}


def _get_tax_group(tip_afe_igv: TipoAfectacionIGV) -> str:
    """Map TipoAfectacionIGV to tax group key."""
    mapping = {
        TipoAfectacionIGV.GRAVADO: "IGV",
        TipoAfectacionIGV.GRAVADO_GRATUITO: "GRA",
        TipoAfectacionIGV.IVAP: "IVAP",
        TipoAfectacionIGV.EXONERADO: "EXO",
        TipoAfectacionIGV.INAFECTO: "INA",
    }
    return mapping.get(tip_afe_igv, "IGV")


def compute_line_amounts(detalles: list[Detalle]) -> list[dict[str, Any]]:
    """Compute per-line amounts for template rendering."""
    results = []
    for det in detalles:
        cantidad = Decimal(str(det.cantidad))

        if det.mto_valor_unitario is not None:
            valor_unitario = Decimal(str(det.mto_valor_unitario))
        else:
            precio_unitario = Decimal(str(det.mto_precio_unitario))
            igv_rate = Decimal(str(det.porcentaje_igv)) / Decimal("100")
            valor_unitario = (precio_unitario / (Decimal("1") + igv_rate)).quantize(
                Decimal("0.01"), rounding=ROUND_HALF_UP
            )

        line_extension = (cantidad * valor_unitario).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )

        igv_rate = Decimal(str(det.porcentaje_igv)) / Decimal("100")
        igv = (line_extension * igv_rate).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )

        if det.mto_precio_unitario is not None:
            precio_ref = Decimal(str(det.mto_precio_unitario))
        else:
            precio_ref = (valor_unitario * (Decimal("1") + igv_rate)).quantize(
                Decimal("0.01"), rounding=ROUND_HALF_UP
            )

        tax_group = _get_tax_group(det.tip_afe_igv)

        results.append({
            "descripcion": det.descripcion,
            "codigo": det.codigo or "",
            "unidad": det.unidad.value,
            "cantidad": cantidad,
            "valor_unitario": valor_unitario,
            "precio_unitario": precio_ref,
            "line_extension": line_extension,
            "igv": igv,
            "porcentaje_igv": Decimal(str(det.porcentaje_igv)),
            "tax_group": tax_group,
        })
    return results


def compute_totals(
    detalles: list[Detalle],
    line_amounts: list[dict[str, Any]],
) -> dict[str, Decimal]:
    """Compute document totals from line amounts."""
    total_gravada = sum(
        (la["line_extension"] for la in line_amounts), Decimal("0")
    )
    total_igv = sum(
        (la["igv"] for la in line_amounts), Decimal("0")
    )
    total_venta = total_gravada + total_igv

    return {
        "total_gravada": total_gravada,
        "total_igv": total_igv,
        "total_venta": total_venta,
    }
