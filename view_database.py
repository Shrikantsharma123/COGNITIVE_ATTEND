"""
Simple script to view and analyze the attendance database.
"""

import argparse
from datetime import datetime, date
from pathlib import Path
import pandas as pd

from src.database import AttendanceDatabase


def view_today(db_path: Path):
    """View today's attendance."""
    db = AttendanceDatabase(db_path)
    today = datetime.now().date().isoformat()
    records = db.get_today_summary()
    
    if not records:
        print(f"\nNo records found for today ({today})")
        return
    
    print(f"\n{'='*80}")
    print(f"Attendance for {today}")
    print(f"{'='*80}\n")
    
    # Create DataFrame for better display
    rows = [r.to_dict() for r in records]
    df = pd.DataFrame(rows)
    
    # Display summary
    present = len(df[df['Status'] == 'Present'])
    absent = len(df[df['Status'] == 'Absent'])
    total = len(df)
    
    print(f"Summary: {present} Present, {absent} Absent, {total} Total\n")
    
    # Display detailed records
    print(df.to_string(index=False))
    print()


def view_date(db_path: Path, date_str: str):
    """View attendance for a specific date."""
    db = AttendanceDatabase(db_path)
    records = db.get_date_summary(date_str)
    
    if not records:
        print(f"\nNo records found for {date_str}")
        return
    
    print(f"\n{'='*80}")
    print(f"Attendance for {date_str}")
    print(f"{'='*80}\n")
    
    rows = [r.to_dict() for r in records]
    df = pd.DataFrame(rows)
    print(df.to_string(index=False))
    print()


def view_statistics(db_path: Path, date_str: str = None):
    """View attendance statistics."""
    db = AttendanceDatabase(db_path)
    
    if date_str:
        stats = db.get_statistics(date_str)
        print(f"\nStatistics for {date_str}:")
    else:
        stats = db.get_statistics()
        print(f"\nStatistics for today:")
    
    print(f"  Present: {stats['present']}")
    print(f"  Absent: {stats['absent']}")
    print(f"  Total: {stats['total']}")
    print(f"  Attendance Rate: {(stats['present']/stats['total']*100):.1f}%" if stats['total'] > 0 else "  Attendance Rate: N/A")
    print()


def view_all(db_path: Path):
    """View all records in database."""
    if not db_path.exists():
        print(f"\nDatabase file not found: {db_path}")
        return
    
    df = pd.read_csv(db_path)
    
    if df.empty:
        print("\nDatabase is empty")
        return
    
    print(f"\n{'='*80}")
    print(f"All Attendance Records ({len(df)} total)")
    print(f"{'='*80}\n")
    
    # Group by date
    for date_val in sorted(df['Date'].unique(), reverse=True):
        date_df = df[df['Date'] == date_val]
        present = len(date_df[date_df['Status'] == 'Present'])
        absent = len(date_df[date_df['Status'] == 'Absent'])
        total = len(date_df)
        
        print(f"\n{date_val}: {present} Present, {absent} Absent, {total} Total")
        print("-" * 80)
        print(date_df[['Person ID', 'Status', 'Check-In Time', 'Check-Out Time', 'Total Detections']].to_string(index=False))
    
    print()


def main():
    parser = argparse.ArgumentParser(description="View attendance database")
    parser.add_argument(
        "--database",
        type=Path,
        default=Path("data/attendance_database.csv"),
        help="Path to attendance database CSV",
    )
    parser.add_argument(
        "--today",
        action="store_true",
        help="View today's attendance",
    )
    parser.add_argument(
        "--date",
        type=str,
        help="View attendance for specific date (YYYY-MM-DD)",
    )
    parser.add_argument(
        "--stats",
        action="store_true",
        help="Show statistics",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="View all records",
    )
    
    args = parser.parse_args()
    
    if not args.database.exists():
        print(f"Database file not found: {args.database}")
        print("Run the attendance system first to create the database.")
        return
    
    if args.all:
        view_all(args.database)
    elif args.date:
        view_date(args.database, args.date)
        if args.stats:
            view_statistics(args.database, args.date)
    elif args.today or (not args.all and not args.date):
        view_today(args.database)
        if args.stats:
            view_statistics(args.database)
    elif args.stats:
        view_statistics(args.database)


if __name__ == "__main__":
    main()


