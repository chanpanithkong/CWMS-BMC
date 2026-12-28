"""The customer receipt: 80 mm, English and Khmer. Printed from the stored copy, never from the live records (FR-094)."""
from html import escape
from typing import Any

from app.services.export_service import render_document_pdf

TEXT = {
    "en": {"receipt": "Receipt", "copy": "COPY", "job": "Job", "customer": "Customer", "vehicle": "Vehicle", "date": "Date", "subtotal": "Subtotal", "discount": "Discount", "tax": "Tax", "total": "Total",
           "paid": "Paid", "balance": "Balance", "thanks": "Thank you", "cash": "Cash", "qr": "QR payment", "card": "Card", "bank": "Bank transfer", "deposit": "Deposit"},
    "km": {"receipt": "បង្កាន់ដៃ", "copy": "ច្បាប់ចម្លង", "job": "ការងារ", "customer": "អតិថិជន", "vehicle": "រថយន្ត", "date": "កាលបរិច្ឆេទ", "subtotal": "សរុបរង", "discount": "បញ្ចុះតម្លៃ", "tax": "ពន្ធ", "total": "សរុប",
           "paid": "បានបង់", "balance": "នៅសល់", "thanks": "សូមអរគុណ", "cash": "សាច់ប្រាក់", "qr": "បង់តាម QR", "card": "កាត", "bank": "ផ្ទេរតាមធនាគារ", "deposit": "ប្រាក់កក់"},
    "zh": {"receipt": "收据", "copy": "副本", "job": "工单", "customer": "客户", "vehicle": "车辆", "date": "日期", "subtotal": "小计", "discount": "折扣", "tax": "税费", "total": "合计",
           "paid": "已付", "balance": "待结余额", "thanks": "谢谢惠顾", "cash": "现金", "qr": "扫码支付", "card": "刷卡", "bank": "银行转账", "deposit": "定金"},
}


def money(value: Any, currency: str) -> str:
    return f"{float(value):,.0f} ៛" if currency == "KHR" else f"${float(value):,.2f}"


def render_receipt(data: dict[str, Any], locale: str, copy_no: int, paper: str = "80MM") -> bytes:
    langs = ["km", "en"] if locale == "both" else [locale]

    def t(key: str) -> str:
        return " / ".join(TEXT[x][key] for x in langs)

    cur = data["currency"]
    names = [" / ".join(dict.fromkeys(filter(None, (x["description_km"] if lang == "km" else x["description"] for lang in langs)))) or x["description"] for x in data["lines"]]
    meta = [(t("date"), data["issued_at"]), (t("job"), data["job"]), (t("customer"), data["customer"]), (t("vehicle"), data["vehicle"])]
    sums = [(t("subtotal"), money(data["subtotal"], cur))]
    sums += [(t("discount"), "-" + money(data["discount"], cur))] if float(data["discount"]) else []
    sums += [(t("tax"), money(data["tax"], cur))] if float(data["tax"]) else []
    sums += [(t("total"), money(data["total"], cur))]
    paid = [(t("deposit" if p["deposit"] else p["method"]), money(p["amount"], p["currency"])) for p in data["payments"]]
    rest = [(t("balance"), money(data["balance"], cur))]
    title = t("receipt") + (f" — {t('copy')} {copy_no - 1}" if copy_no > 1 else "")
    org = data["org_km"] if locale == "km" else data["org"]
    try:
        import weasyprint  # type: ignore

        e = lambda x: escape(str(x or ""))  # noqa: E731
        rows = "".join(f"<tr><td>{e(n)}</td><td class=r>{e(money(x['gross'], cur))}</td></tr>" for n, x in zip(names, data["lines"]))
        both = lambda items, cls="": "".join(f"<div class='s {cls}'><span>{e(k)}</span><span>{e(v)}</span></div>" for k, v in items)  # noqa: E731
        height = 105 + 11 * len(data["lines"]) + 7 * (len(paid) + len(sums))
        size = f"80mm {height}mm" if paper == "80MM" else paper
        html = f"""<html><head><meta charset=utf-8><style>@page{{size:{size};margin:4mm}}body{{font-family:'Noto Sans Khmer','Noto Sans CJK SC','Noto Sans',sans-serif;font-size:10px;line-height:1.45;color:#000}}
        h1{{font-size:14px;text-align:center;margin:0}}.c{{text-align:center}}.no{{font-size:12px;font-weight:700;text-align:center;margin:6px 0 2px}}table{{width:100%;border-collapse:collapse;margin:6px 0;border-top:1px dashed #000;border-bottom:1px dashed #000}}
        td{{padding:3px 0;vertical-align:top}}.r{{text-align:right;white-space:nowrap;padding-left:6px}}.s{{display:flex;justify-content:space-between;gap:8px}}.b{{font-weight:700;font-size:12px}}</style></head><body>
        <h1>{e(org)}</h1><div class=c>{e(data['address'])}</div><div class=no>{e(title)}</div><div class=c>{e(data['doc_no'])}</div>{both(meta)}<table>{rows}</table>{both(sums[:-1])}{both(sums[-1:], 'b')}{both(paid)}{both(rest, 'b')}
        <p class=c>{e(t('thanks'))}</p></body></html>"""
        return weasyprint.HTML(string=html).write_pdf()
    except Exception:  # without WeasyPrint (Windows, tests) the simple engine prints the same facts
        return render_document_pdf(title=title, subtitle=data["doc_no"], org_name=org, org_info=data["address"] or "", meta_lines=meta, headers=[t("receipt"), ""],
                                   rows=[[n, money(x["gross"], cur)] for n, x in zip(names, data["lines"])], totals=sums + paid + rest, footer_note=t("thanks"), paper_size=paper)
