"""
Builds workbook/charging-load-profile.xlsx — the depot charging load profile.

The workbook is the deliverable; this script only stamps it out. Everything in it
is a live formula, so changing an assumption re-runs the whole profile in Excel.

Source: data/raw/hdev-depot-charging-2021/ (NREL, BSD-3), the generator behind
Borlaug et al. (2021), Nature Energy 6, 673-682. We use its real fleet operating
days — VMT and on/off-shift windows — and rebuild the charging logic in Excel.

Run:  python3 analysis/build_charging_profile.py
"""

import pandas as pd
from datetime import datetime, timedelta
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SRC = ROOT / "data/raw/hdev-depot-charging-2021/data/fleet-schedules"
OUT = ROOT / "workbook/charging-load-profile.xlsx"

FLEETS = {"fleet1-beverage-delivery": "Beverage",
          "fleet2-warehouse-delivery": "Warehouse",
          "fleet3-food-delivery": "Food"}

YELLOW = PatternFill("solid", fgColor="F9EEDA")      # input you can change
HEAD   = PatternFill("solid", fgColor="F0EFEC")      # header
BOLD   = Font(bold=True)
BLUE   = Font(color="1F4E79")                        # fixed value from source data
TITLE  = Font(bold=True, size=13)


def to_hours(s):
    h, m, sec = map(int, s.split(":"))
    return h + m / 60 + sec / 3600


def load_vehicle_days():
    """One row per vehicle-day: VMT driven, when it plugs in, how long it dwells."""
    rows = []
    for folder, name in FLEETS.items():
        s = pd.read_csv(SRC / folder / "veh_schedules.csv")
        s["start_h"] = s.start_time.map(to_hours)
        s["end_h"] = s.end_time.map(to_hours)
        on = s[s.on_shift == 1]
        g = on.groupby("veh_op_day_id").agg(
            vmt=("vmt", "sum"), plug_in=("end_h", "max"), first_on=("start_h", "min"))
        # dwell runs from the end of the last shift to the start of the next day's first
        g["dwell"] = 24 - g.plug_in + g.first_on
        for vid, r in g.iterrows():
            rows.append((name, int(vid), round(r.vmt, 2), round(r.plug_in, 4), round(r.dwell, 4)))
    return rows


def sheet_readme(wb):
    ws = wb.create_sheet("README")
    ws.column_dimensions["A"].width = 100
    lines = [
        ("Depot charging load profile", TITLE),
        ("", None),
        ("What this is", BOLD),
        ("An 8,760-hour charging load profile for a freight charging hub, built from real", None),
        ("fleet operating days. Everything is a live formula: change an assumption and the", None),
        ("whole profile re-runs.", None),
        ("", None),
        ("Colour convention", BOLD),
        ("Yellow cells are inputs you can change. Blue text is a fixed value taken from the", None),
        ("source data. Black text is a live formula.", None),
        ("", None),
        ("Sheets", BOLD),
        ("Assumptions     every input, in one place. Start here.", None),
        ("Veh_Days        412 real vehicle-days: VMT, plug-in time, dwell hours.", None),
        ("Hourly_Matrix   kWh drawn in each hour by each vehicle-day. The engine.", None),
        ("Daily_Profile   the 24-hour depot shape, in MW.", None),
        ("Profile_8760    the full year. This is the sheet the PyPSA model reads.", None),
        ("Checks          does the answer make sense? Read this before trusting anything.", None),
        ("", None),
        ("How the charging logic works", BOLD),
        ("Each vehicle-day needs VMT x kWh/mile of energy, divided by charging efficiency.", None),
        ("It plugs in when its last shift ends and charges at full charger power until it is", None),
        ("full or until its next shift starts, whichever comes first. Energy it could not take", None),
        ("in time is counted as unserved - watch that number on Checks.", None),
        ("", None),
        ("This is immediate (uncontrolled) charging: trucks charge as soon as they plug in.", None),
        ("That is deliberate. Our outline treats charging as inflexible, so this is the hardest", None),
        ("case for the thesis - no load shifting helping us, the solar and battery do the work.", None),
        ("", None),
        ("Source", BOLD),
        ("Fleet operating days from NREL's hdev-depot-charging-2021 (BSD-3), the generator", None),
        ("behind Borlaug et al. (2021), Nature Energy 6, 673-682. Three delivery fleets:", None),
        ("beverage, warehouse and food. Magnitude should be sanity-checked against NACFE", None),
        ("Run on Less - Electric DEPOT.", None),
        ("", None),
        ("Rebuild this file with: python3 analysis/build_charging_profile.py", None),
    ]
    for i, (text, font) in enumerate(lines, start=1):
        c = ws.cell(row=i, column=1, value=text)
        if font:
            c.font = font
    return ws


def sheet_assumptions(wb):
    ws = wb.create_sheet("Assumptions")
    ws.column_dimensions["A"].width = 42
    ws.column_dimensions["B"].width = 14
    ws.column_dimensions["C"].width = 56

    def row(r, label, value, note, fmt=None, inp=True):
        ws.cell(r, 1, label).font = BOLD
        c = ws.cell(r, 2, value)
        if inp:
            c.fill = YELLOW
        if fmt:
            c.number_format = fmt
        ws.cell(r, 3, note)

    ws.cell(1, 1, "Assumptions").font = TITLE
    ws.cell(2, 1, "Yellow cells are yours to change. Everything downstream follows.")

    ws.cell(4, 1, "Hub").font = BOLD
    row(5, "Trucks served per day", 250, "Scales the whole profile. Drives peak MW.", "#,##0")
    row(6, "Energy use (kWh per mile)", 2.0, "Class 8 battery-electric, loaded. 1.7-2.5 is the usual range.", "0.00")
    row(7, "Charger power per truck (kW)", 350, "350 is today's standard. 750 and 1200 kW are the MCS tiers.", "#,##0")
    row(8, "Charging efficiency", 0.92, "AC-to-battery. Grid draw is higher than energy delivered.", "0%")

    ws.cell(10, 1, "Fleet mix").font = BOLD
    ws.cell(10, 3, "Shares must total 100%. Each fleet has a different dwell pattern.")
    row(11, "Beverage delivery", 0.34, "Plugs in ~18:00, dwells 14.3 h, 76 miles/day.", "0%")
    row(12, "Warehouse delivery", 0.33, "Plugs in ~17:12, dwells 15.5 h, 82 miles/day.", "0%")
    row(13, "Food delivery", 0.33, "Plugs in ~15:26, dwells 12.2 h, 130 miles/day. Early starts.", "0%")
    ws.cell(14, 1, "Total").font = BOLD
    ws.cell(14, 2, "=SUM(B11:B13)").number_format = "0%"
    ws.cell(14, 3, '=IF(ABS(B14-1)<0.001,"OK","Shares do not total 100%")')

    ws.cell(16, 1, "Day type").font = BOLD
    ws.cell(16, 3, "Freight drops at weekends. Share of a weekday's traffic.")
    row(17, "Saturday factor", 0.60, "", "0%")
    row(18, "Sunday factor", 0.45, "", "0%")

    ws.cell(20, 1, "Seasonal factor by month").font = BOLD
    ws.cell(20, 3, "Multiplies the whole day. 1.00 = same as the annual average.")
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    for i, m in enumerate(months):
        ws.cell(21 + i, 1, m)
        c = ws.cell(21 + i, 2, 1.00)
        c.fill = YELLOW
        c.number_format = "0.00"
    ws.cell(21, 3, "Defaults are flat. Change if you have seasonal freight data.")
    return ws


def sheet_veh_days(wb, rows):
    ws = wb.create_sheet("Veh_Days")
    heads = ["Fleet", "Vehicle-day", "VMT", "Plug-in hour", "Dwell hours",
             "Energy needed (kWh)", "Hours to charge", "Hours available",
             "Unserved (kWh)", "Charge start", "Charge end"]
    for j, h in enumerate(heads, start=1):
        c = ws.cell(1, j, h)
        c.font = BOLD
        c.fill = HEAD
        c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "A2"
    for j, w in enumerate([12, 12, 9, 13, 12, 15, 13, 14, 13, 12, 12], start=1):
        ws.column_dimensions[get_column_letter(j)].width = w

    A = "Assumptions!"
    for i, (fleet, vid, vmt, plug, dwell) in enumerate(rows, start=2):
        ws.cell(i, 1, fleet).font = BLUE
        ws.cell(i, 2, vid).font = BLUE
        ws.cell(i, 3, vmt).font = BLUE
        ws.cell(i, 4, plug).font = BLUE
        ws.cell(i, 5, dwell).font = BLUE
        ws.cell(i, 6, f"=C{i}*{A}$B$6/{A}$B$8").number_format = "#,##0"
        ws.cell(i, 7, f"=F{i}/{A}$B$7").number_format = "0.00"
        ws.cell(i, 8, f"=MIN(G{i},E{i})").number_format = "0.00"
        ws.cell(i, 9, f"=MAX(0,G{i}-E{i})*{A}$B$7").number_format = "#,##0"
        ws.cell(i, 10, f"=D{i}").number_format = "0.00"
        ws.cell(i, 11, f"=J{i}+H{i}").number_format = "0.00"
    return ws, len(rows)


def sheet_matrix(wb, n):
    ws = wb.create_sheet("Hourly_Matrix")
    ws.cell(1, 1, "Fleet").font = BOLD
    ws.cell(1, 2, "Vehicle-day").font = BOLD
    for h in range(24):
        c = ws.cell(1, 3 + h, h)
        c.font = BOLD
        c.fill = HEAD
        c.number_format = "0"
    ws.cell(1, 27, "Row total kWh").font = BOLD
    ws.freeze_panes = "C2"
    ws.column_dimensions["A"].width = 12
    ws.column_dimensions["B"].width = 12
    ws.column_dimensions[get_column_letter(27)].width = 14

    last = n + 1
    for i in range(2, last + 1):
        ws.cell(i, 1, f"=Veh_Days!A{i}")
        ws.cell(i, 2, f"=Veh_Days!B{i}")
        for h in range(24):
            col = 3 + h
            # overlap of [start, end) with [h, h+1), plus the part that wraps past midnight
            f = (f"=(MAX(0,MIN(Veh_Days!$K{i},{h+1})-MAX(Veh_Days!$J{i},{h}))"
                 f"+MAX(0,MIN(Veh_Days!$K{i}-24,{h+1})-{h}))*Assumptions!$B$7")
            ws.cell(i, col, f).number_format = "#,##0"
        ws.cell(i, 27, f"=SUM(C{i}:Z{i})").number_format = "#,##0"
    return ws, last


def sheet_daily(wb, last):
    ws = wb.create_sheet("Daily_Profile")
    heads = ["Hour", "Beverage kW/truck", "Warehouse kW/truck", "Food kW/truck",
             "Blended kW/truck", "Depot MW"]
    for j, h in enumerate(heads, start=1):
        c = ws.cell(1, j, h)
        c.font = BOLD
        c.fill = HEAD
        c.alignment = Alignment(wrap_text=True, vertical="top")
    for j, w in enumerate([7, 16, 16, 14, 15, 11], start=1):
        ws.column_dimensions[get_column_letter(j)].width = w
    ws.freeze_panes = "A2"

    rng = f"Hourly_Matrix!$A$2:$A${last}"
    for h in range(24):
        r = 2 + h
        col = get_column_letter(3 + h)
        ws.cell(r, 1, h)
        for j, name in enumerate(["Beverage", "Warehouse", "Food"], start=2):
            ws.cell(r, j, f'=AVERAGEIF({rng},"{name}",Hourly_Matrix!{col}$2:{col}${last})'
                    ).number_format = "#,##0"
        ws.cell(r, 5, f"=B{r}*Assumptions!$B$11+C{r}*Assumptions!$B$12+D{r}*Assumptions!$B$13"
                ).number_format = "#,##0"
        ws.cell(r, 6, f"=E{r}*Assumptions!$B$5/1000").number_format = "0.00"

    ws.cell(27, 1, "Total").font = BOLD
    ws.cell(27, 5, "=SUM(E2:E25)").number_format = "#,##0"
    ws.cell(27, 6, "=SUM(F2:F25)").number_format = "0.0"
    ws.cell(27, 7, "MWh per weekday").font = BOLD
    return ws


def sheet_8760(wb):
    ws = wb.create_sheet("Profile_8760")
    heads = ["Datetime", "Month", "Weekday", "Hour", "Day factor", "Month factor", "MW"]
    for j, h in enumerate(heads, start=1):
        c = ws.cell(1, j, h)
        c.font = BOLD
        c.fill = HEAD
    for j, w in enumerate([19, 8, 9, 7, 11, 13, 10], start=1):
        ws.column_dimensions[get_column_letter(j)].width = w
    ws.freeze_panes = "A2"

    start = datetime(2026, 1, 1)
    for i in range(8760):
        r = i + 2
        dt = start + timedelta(hours=i)
        c = ws.cell(r, 1, dt)
        c.number_format = "yyyy-mm-dd hh:mm"
        ws.cell(r, 2, f"=MONTH(A{r})")
        ws.cell(r, 3, f"=WEEKDAY(A{r},2)")          # 1=Mon … 7=Sun
        ws.cell(r, 4, f"=HOUR(A{r})")
        ws.cell(r, 5, f"=IF(C{r}=6,Assumptions!$B$17,IF(C{r}=7,Assumptions!$B$18,1))"
                ).number_format = "0.00"
        ws.cell(r, 6, f"=INDEX(Assumptions!$B$21:$B$32,B{r})").number_format = "0.00"
        ws.cell(r, 7, f"=INDEX(Daily_Profile!$F$2:$F$25,D{r}+1)*E{r}*F{r}"
                ).number_format = "0.000"
    return ws


def sheet_checks(wb):
    ws = wb.create_sheet("Checks")
    ws.column_dimensions["A"].width = 44
    ws.column_dimensions["B"].width = 14
    ws.column_dimensions["C"].width = 62
    ws.cell(1, 1, "Checks").font = TITLE
    ws.cell(2, 1, "Read this before trusting the profile.")

    def row(r, label, formula, note, fmt="#,##0"):
        ws.cell(r, 1, label).font = BOLD
        ws.cell(r, 2, formula).number_format = fmt
        ws.cell(r, 3, note)

    ws.cell(4, 1, "Scale").font = BOLD
    row(5, "Peak grid draw (MW)", "=MAX(Profile_8760!G2:G8761)", "The interconnection the hub would need without solar or battery.", "0.00")
    row(6, "Average draw (MW)", "=AVERAGE(Profile_8760!G2:G8761)", "", "0.00")
    row(7, "Load factor", "=B6/B5", "Flat is cheap to connect. Peaky is expensive.", "0%")
    row(8, "Annual energy (GWh)", "=SUM(Profile_8760!G2:G8761)/1000", "", "0.0")
    row(9, "Energy per weekday (MWh)", "=Daily_Profile!F27", "", "0.0")

    ws.cell(11, 1, "Reality check").font = BOLD
    row(12, "NACFE largest depot (MWh/day)", 40.2, "Schneider South El Monte, fully electrified. Measured study.", "0.0")
    row(13, "This hub vs. that depot", "=B9/B12", "Above ~3x, this is a multi-fleet hub, not a depot. Say so.", "0.0x")

    ws.cell(15, 1, "Does the charging fit?").font = BOLD
    row(16, "Unserved energy (kWh/day, per truck avg)", "=AVERAGE(Veh_Days!I2:I413)", "Energy trucks could not take before their next shift.", "#,##0")
    row(17, "Unserved share of demand", "=SUM(Veh_Days!I2:I413)/SUM(Veh_Days!F2:F413)", "Above a few percent: chargers too slow, or dwell too short.", "0.0%")
    row(18, "Trucks needing a full dwell", "=COUNTIF(Veh_Days!I2:I413,\">0\")", "Out of 412 vehicle-days.", "#,##0")

    ws.cell(20, 1, "Timing").font = BOLD
    row(21, "Peak hour of day", "=INDEX(Daily_Profile!A2:A25,MATCH(MAX(Daily_Profile!F2:F25),Daily_Profile!F2:F25,0))", "Compare against when the pocket is curtailing.", "0")
    row(22, "Share of energy 22:00-06:00", "=SUMIFS(Profile_8760!G2:G8761,Profile_8760!D2:D8761,\">=22\")+SUMIFS(Profile_8760!G2:G8761,Profile_8760!D2:D8761,\"<6\")", "Overnight share. Matters if the anchor pocket is wind.", "#,##0")
    row(23, "Share of energy 10:00-15:00", "=SUMIFS(Profile_8760!G2:G8761,Profile_8760!D2:D8761,\">=10\",Profile_8760!D2:D8761,\"<15\")", "Midday belly share. Matters if the pocket is solar.", "#,##0")
    return ws


def main():
    rows = load_vehicle_days()
    wb = Workbook()
    wb.remove(wb.active)
    sheet_readme(wb)
    sheet_assumptions(wb)
    _, n = sheet_veh_days(wb, rows)
    _, last = sheet_matrix(wb, n)
    sheet_daily(wb, last)
    sheet_8760(wb)
    sheet_checks(wb)
    OUT.parent.mkdir(exist_ok=True)
    wb.save(OUT)
    print(f"wrote {OUT}  ({OUT.stat().st_size/1e6:.1f} MB, {n} vehicle-days)")


if __name__ == "__main__":
    main()
