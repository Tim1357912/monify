from fastapi import APIRouter, Depends, Query, Response, HTTPException
import logging
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_active_user
from app.models.user import User, UserRole
from app.services.report import ReportService
import csv
import io
from pathlib import Path
from datetime import datetime
import json

router = APIRouter()
logger = logging.getLogger(__name__)

@router.get("/summary")
async def get_financial_summary(
    period: str = "month",
    user_id: str | None = Query(None, description="Admin-only: specify user to summarize"),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get financial summary report"""
    report_service = ReportService(db)
    target_user = current_user.id if not (user_id and current_user.role == UserRole.ADMIN) else user_id
    summary = await report_service.get_financial_summary(target_user, period)
    return summary

@router.get("/budgets")
async def get_budget_progress(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get budget progress report"""
    report_service = ReportService(db)
    budget_progress = await report_service.get_budget_progress(current_user.id)
    return budget_progress

@router.get("/goals")
async def get_goals_progress(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get goals progress report"""
    report_service = ReportService(db)
    goals_progress = await report_service.get_goals_progress(current_user.id)
    return goals_progress

@router.get("/loans")
async def get_loans_summary(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get loans summary report"""
    report_service = ReportService(db)
    loans_summary = await report_service.get_loans_summary(current_user.id)
    return loans_summary

@router.get("/insights")
async def get_ai_insights(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get AI-powered financial insights"""
    # Placeholder for AI insights
    return {
        "message": "AI insights will be implemented with machine learning models",
        "insights": [
            "Consider reducing spending in the Entertainment category",
            "You are on track to meet your savings goal",
            "Your budget for Groceries is 15% over the average"
        ]
    }

@router.get("/export")
async def export_report(
    format: str = "pdf",
    period: str = "month",
    user_id: str | None = Query(None, description="Admin-only: specify user to export"),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Export financial report to a file and return its download URL.
    Files are written under uploads/reports and served via /uploads static route.
    Supported formats: csv, excel/xlsx, pdf.
    """
    report_service = ReportService(db)
    target_user = current_user.id if not (user_id and current_user.role == UserRole.ADMIN) else user_id
    data = await report_service.get_financial_summary(target_user, period)

    # Ensure directories
    base_dir = Path("uploads")
    reports_dir = base_dir / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)

    # Compose filename with timestamp for uniqueness
    ts = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    fmt = format.lower()
    if fmt == "excel":
        fmt = "xlsx"

    def build_path(ext: str) -> Path:
        return reports_dir / f"{target_user}_{period}_{ts}.{ext}"

    # Always include a minimal CSV writer fallback
    def write_csv(path: Path) -> None:
        with path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["period","start_date","end_date","total_income","total_expense","balance"]) 
            writer.writerow([
                data.get("period"), data.get("start_date"), data.get("end_date"),
                data.get("total_income"), data.get("total_expense"), data.get("balance")
            ])
            # Optional: write top categories
            top = data.get("top_categories") or []
            writer.writerow([])
            writer.writerow(["Top Expense Categories"]) 
            writer.writerow(["category","amount"]) 
            for row in top:
                writer.writerow([row.get("category"), row.get("amount")])

    if fmt == "csv":
        path = build_path("csv")
        write_csv(path)
        download_url = f"/uploads/reports/{path.name}"
        return {"message": "CSV exported", "download_url": download_url, "filename": path.name}

    if fmt in ("xlsx",):
        path = build_path("xlsx")
        try:
            # Lazy import to avoid mandatory dependency if not used
            from openpyxl import Workbook
            wb = Workbook()
            ws = wb.active
            ws.title = "Summary"
            ws.append(["Financial Summary"])
            ws.append([])
            ws.append(["Period", data.get("period")])
            ws.append(["Start Date", data.get("start_date")])
            ws.append(["End Date", data.get("end_date")])
            ws.append(["Total Income", data.get("total_income")])
            ws.append(["Total Expense", data.get("total_expense")])
            ws.append(["Balance", data.get("balance")])
            ws.append([])
            ws.append(["Top Expense Categories"]) 
            ws.append(["Category", "Amount"]) 
            for row in (data.get("top_categories") or []):
                ws.append([row.get("category"), row.get("amount")])
            wb.save(path)
            download_url = f"/uploads/reports/{path.name}"
            return {"message": "Excel exported", "download_url": download_url, "filename": path.name}
        except ModuleNotFoundError as e:
            # Fallback: write CSV and include diagnostic message
            logger.exception("Excel export failed due to missing module")
            csv_path = build_path("csv")
            write_csv(csv_path)
            download_url = f"/uploads/reports/{csv_path.name}"
            return {"message": f"Excel export fallback (missing module): {e}", "download_url": download_url, "filename": csv_path.name}
        except Exception as e:
            logger.exception("Excel export failed with unexpected error")
            csv_path = build_path("csv")
            write_csv(csv_path)
            download_url = f"/uploads/reports/{csv_path.name}"
            return {"message": f"Excel export fallback (error): {type(e).__name__}: {e}", "download_url": download_url, "filename": csv_path.name}

    if fmt == "pdf":
        path = build_path("pdf")
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.pdfgen import canvas
            c = canvas.Canvas(str(path), pagesize=A4)
            width, height = A4
            x, y = 50, height - 50
            c.setFont("Helvetica-Bold", 16)
            c.drawString(x, y, "Financial Summary")
            c.setFont("Helvetica", 11)
            y -= 24
            lines = [
                f"Period: {data.get('period')}",
                f"Start: {data.get('start_date')}",
                f"End: {data.get('end_date')}",
                f"Total Income: {data.get('total_income')}",
                f"Total Expense: {data.get('total_expense')}",
                f"Balance: {data.get('balance')}",
            ]
            for line in lines:
                c.drawString(x, y, line)
                y -= 16
            y -= 8
            c.setFont("Helvetica-Bold", 12)
            c.drawString(x, y, "Top Expense Categories")
            y -= 18
            c.setFont("Helvetica", 11)
            for row in (data.get("top_categories") or []):
                txt = f"- {row.get('category')}: {row.get('amount')}"
                c.drawString(x, y, txt)
                y -= 14
                if y < 60:
                    c.showPage(); y = height - 50; c.setFont("Helvetica", 11)
            c.showPage()
            c.save()
            download_url = f"/uploads/reports/{path.name}"
            return {"message": "PDF exported", "download_url": download_url, "filename": path.name}
        except ModuleNotFoundError as e:
            # Fallback to CSV if reportlab or its deps are missing
            logger.exception("PDF export failed due to missing module")
            csv_path = build_path("csv")
            write_csv(csv_path)
            download_url = f"/uploads/reports/{csv_path.name}"
            return {"message": f"PDF export fallback (missing module): {e}", "download_url": download_url, "filename": csv_path.name}
        except Exception as e:
            logger.exception("PDF export failed with unexpected error")
            csv_path = build_path("csv")
            write_csv(csv_path)
            download_url = f"/uploads/reports/{csv_path.name}"
            return {"message": f"PDF export fallback (error): {type(e).__name__}: {e}", "download_url": download_url, "filename": csv_path.name}

    raise HTTPException(status_code=400, detail=f"Unsupported export format: {format}")