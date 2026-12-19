"""Printable manual version of the CCU tracker's Initial Workup (index.html).

Mirrors the tracker's sections and fields in the same head-to-toe order so a
paper copy can be keyed into the app later. Run: python3 tools/manual_workup_form.py out.pdf
"""
import sys
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor, white, black

pdfmetrics.registerFont(TTFont('Sans', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
pdfmetrics.registerFont(TTFont('SansB', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))

W, H = letter
M = 32
CW = W - 2 * M
DARK, MID, LIGHT, GREY = HexColor('#1F4E79'), HexColor('#2E75B6'), HexColor('#D5E8F0'), HexColor('#595959')
LINE = HexColor('#8C8C8C')


class Form:
    def __init__(self, path):
        self.c = canvas.Canvas(path, pagesize=letter)
        self.c.setTitle('CCU Patient Workup — Manual Form')
        self.page = 0
        self.new_page()

    # ── page furniture ──
    def new_page(self):
        if self.page:
            self.footer()
            self.c.showPage()
        self.page += 1
        self.y = H - M
        c = self.c
        c.setFont('SansB', 8); c.setFillColor(DARK)
        c.drawString(M, self.y, 'CCU Tracker — Initial Workup (manual form)')
        c.setFont('Sans', 7.5); c.setFillColor(GREY)
        c.drawRightString(W - M, self.y, 'Initials: ________   Room/Bed: ________   Page %d' % self.page)
        c.setStrokeColor(MID); c.setLineWidth(0.8); c.line(M, self.y - 4, W - M, self.y - 4)
        self.y -= 16

    def footer(self):
        c = self.c
        c.setFont('Sans', 6.5); c.setFillColor(GREY)
        c.drawCentredString(W / 2, 18, 'Record initials only — no names, MRN, health card number or date of birth. '
                            'Key into the CCU Tracker, then dispose of per hospital privacy policy.')

    def need(self, h):
        if self.y - h < M + 10:
            self.new_page()

    # ── building blocks ──
    def section(self, title, h_hint=40):
        self.need(h_hint)
        c = self.c
        c.setFillColor(MID); c.rect(M, self.y - 13, CW, 14, stroke=0, fill=1)
        c.setFillColor(white); c.setFont('SansB', 9); c.drawString(M + 5, self.y - 9.5, title)
        self.y -= 19

    def sub(self, title):
        self.need(16)
        self.c.setFillColor(DARK); self.c.setFont('SansB', 8)
        self.c.drawString(M, self.y - 7, title)
        self.y -= 12

    def box(self, x, y, s=7):
        self.c.setStrokeColor(black); self.c.setLineWidth(0.6); self.c.rect(x, y, s, s, stroke=1, fill=0)

    def field(self, x, y, label, w):
        """Label followed by a write-on line, total width w."""
        c = self.c
        c.setFillColor(black); c.setFont('Sans', 7.5)
        lw = c.stringWidth(label + ' ', 'Sans', 7.5)
        c.drawString(x, y, label)
        c.setStrokeColor(LINE); c.setLineWidth(0.5); c.line(x + lw, y - 1.5, x + w - 6, y - 1.5)

    def choice(self, x, y, label, options):
        c = self.c
        c.setFillColor(black); c.setFont('Sans', 7.5)
        c.drawString(x, y, label); x += c.stringWidth(label + '  ', 'Sans', 7.5)
        for o in options:
            self.box(x, y - 1.5); x += 10
            c.drawString(x, y, o); x += c.stringWidth(o, 'Sans', 7.5) + 8
        return x

    def row(self, items, gap=15):
        """items: list of (kind, label, width, options?) laid left to right; widths are fractions of CW."""
        self.need(gap + 4)
        x = M; y = self.y - 8
        for it in items:
            kind, label, frac = it[0], it[1], it[2]
            w = CW * frac
            if kind == 'f':
                self.field(x, y, label, w)
            else:
                self.choice(x, y, label, it[3])
            x += w
        self.y -= gap

    def lines(self, label, n):
        self.need(14 + n * 14)
        c = self.c
        c.setFont('Sans', 7.5); c.setFillColor(black)
        if label:
            c.drawString(M, self.y - 8, label); self.y -= 10
        for _ in range(n):
            self.y -= 14
            c.setStrokeColor(LINE); c.setLineWidth(0.5); c.line(M, self.y, W - M, self.y)
        self.y -= 4

    def checks(self, x, y, items, colw):
        """Checklist items with a note line; returns the lowest y used."""
        c = self.c
        for t, note in items:
            self.box(x, y - 1.5)
            c.setFont('Sans', 7.5); c.setFillColor(black); c.drawString(x + 10, y, t)
            tw = c.stringWidth(t + ' ', 'Sans', 7.5)
            if note:
                c.setFont('Sans', 6); c.setFillColor(GREY); c.drawString(x + 10, y - 7.5, note)
            c.setStrokeColor(LINE); c.setLineWidth(0.5)
            c.line(x + 12 + tw, y - 1.5, x + colw - 6, y - 1.5)
            y -= 17 if note else 12
        return y

    def table(self, headers, fracs, nrows, rowh=14):
        self.need(14 + nrows * rowh)
        c = self.c
        top = self.y
        c.setFillColor(LIGHT); c.rect(M, top - 12, CW, 12, stroke=0, fill=1)
        x = M
        c.setFillColor(DARK); c.setFont('SansB', 7)
        for h, f in zip(headers, fracs):
            c.drawString(x + 3, top - 9, h); x += CW * f
        c.setStrokeColor(LINE); c.setLineWidth(0.5)
        y = top - 12
        for _ in range(nrows):
            y -= rowh; c.line(M, y, W - M, y)
        x = M
        for f in fracs[:-1]:
            x += CW * f; c.line(x, top, x, y)
        c.rect(M, y, CW, top - y, stroke=1, fill=0)
        self.y = y - 6

    def save(self):
        self.footer()
        self.c.save()


def build(path):
    f = Form(path)
    c = f.c
    # Title
    c.setFont('SansB', 15); c.setFillColor(DARK); c.drawString(M, f.y - 12, 'CCU Patient Workup')
    c.setFont('Sans', 8.5); c.setFillColor(MID)
    c.drawString(M, f.y - 24, 'Manual form — same sections and order as the CCU Tracker Initial Workup')
    f.y -= 34

    f.section('Patient')
    f.row([('f', 'Initials', .18), ('f', 'Room / Bed', .18), ('f', 'Age', .12), ('f', 'Admit date', .2),
           ('c', 'Unit', .32, ['CCU', 'Floor — IM MD', 'Floor — Hosp.'])])
    f.row([('f', 'Diagnosis / RFA', .52), ('f', 'EF %', .14), ('f', 'A1C', .14), ('f', 'CrCl (mL/min)', .2)])
    f.row([('c', 'Sex', .16, ['M', 'F']), ('f', 'Weight (kg)', .18), ('f', 'Allergies / intolerances (reaction)', .66)])
    c.setFont('Sans', 6.3); c.setFillColor(GREY)
    c.drawString(M, f.y - 2, 'CrCl (Cockcroft-Gault, Cr in µmol/L) = (140 − age) × weight × 1.23 (men) or 1.04 (women) ÷ Cr')
    f.y -= 12
    f.lines('Past Medical History', 2)

    # Infusions
    f.section('Infusions')
    f.row([('c', '', .5, ['Patient on IV infusions'])], gap=13)
    groups = [
        ('Sedatives', [('Propofol', 'mcg/kg/min'), ('Fentanyl', 'mcg/hr'), ('Dexmedetomidine', 'mcg/kg/hr'), ('Ketamine', 'mg/kg/hr'), ('Midazolam', 'mg/hr')]),
        ('Vasopressor / Inotrope', [('Norepinephrine', 'mcg/kg/min'), ('Vasopressin', 'units/hr'), ('Milrinone', 'mcg/kg/min'), ('Dobutamine', 'mcg/kg/min')]),
        ('Cardiac', [('Amiodarone', 'mg/min'), ('Isoproterenol', 'mcg/min'), ('Nitroglycerin', 'mcg/min'), ('Heparin', 'units/hr'), ('Furosemide', 'mg/hr')]),
        ('IV Fluids', [('Na bicarbonate', 'mL/hr'), ('RL', 'mL/hr'), ('NS', 'mL/hr'), ('D5', 'mL/hr'), ('D5NS', 'mL/hr'), ('Other', 'mL/hr')]),
    ]
    f.need(95)
    colw = CW / 4
    top = f.y; low = top
    for i, (g, items) in enumerate(groups):
        x = M + i * colw
        c.setFont('SansB', 7.5); c.setFillColor(DARK); c.drawString(x, top - 7, g)
        y = top - 19
        for name, unit in items:
            f.box(x, y - 1.5)
            c.setFont('Sans', 7); c.setFillColor(black); c.drawString(x + 10, y, name)
            c.setStrokeColor(LINE); c.setLineWidth(0.5)
            c.line(x + 80, y - 1.5, x + colw - 42, y - 1.5)
            c.setFont('Sans', 5.5); c.setFillColor(GREY); c.drawString(x + colw - 40, y, unit)
            y -= 12
        low = min(low, y)
    f.y = low - 2
    f.row([('f', 'Other infusions', 1.0)])

    f.section('Neuro')
    f.row([('f', 'General', .4), ('f', 'GCS', .15), ('f', 'RASS', .15), ('f', 'Limb movement', .3)])
    f.row([('f', 'Imaging', .45), ('f', 'Plan', .55)])

    f.section('CV', 150)
    f.row([('f', 'General', .34), ('f', 'Rhythm', .22), ('f', 'BP', .16), ('c', 'Edema', .28, ['None', '1+', '2+', '3+'])])
    f.row([('f', 'TnI', .18), ('f', 'LDL', .16), ('f', 'Lactate', .16), ('f', 'BNP', .18), ('f', 'K⁺', .16), ('f', 'Mg²⁺', .16)])
    f.row([('f', 'Angio', .3), ('f', 'Echo', .27), ('f', 'ECG', .25), ('f', 'QTc (ms)', .18)])
    c.setFont('Sans', 6.3); c.setFillColor(HexColor('#C00000'))
    c.drawString(M, f.y - 2, 'QTc > 500 ms: review QT-prolonging drugs, K⁺ and Mg²⁺ (urgent follow-up).')
    f.y -= 12
    conds = [
        ('HFrEF (≤40%; ESC 2026 <50%)', None, [('ARNI / ACEi / ARB', 'continued, held or CI — document why'), ('BB', None), ('MRA', 'EF ≤40% + HF or DM'), ('SGLT2i', None)]),
        ('HFpEF (EF >40%, HF)', None, [('SGLT2i', None), ('MRA', 'spironolactone, eplerenone or finerenone'), ('GLP-1 RA if obese', 'EF ≥45% and BMI ≥30')]),
        ('Atrial fibrillation', None, [('CHADS-65 applied', 'age ≥65 or any CHADS₂ factor → OAC'), ('OAC indicated & renal-dosed', 'assess bleeding risk (HAS-BLED)'), ('DOAC dose criteria checked', 'apixaban 2.5 mg only if 2 of: ≥80 y, ≤60 kg, SCr ≥133'), ('Rate / rhythm plan clear', None)]),
        ('ACS', 'EF < 40%?', [('ASA', None), ('P2Y12 inhibitor', None), ('High-intensity statin', None), ('ACEi/ARB', 'per EF'), ('BB', 'per EF'), ('MRA', 'only if EF < 40%'), ('PPI if high GI-bleed risk', 'pantoprazole if on clopidogrel'), ('LDL-C recheck 4–8 wk', 'add-on if ≥1.8 (CCS); ESC/ACC <1.4'), ('PDE5i / nitrate counselling', None)]),
        ('Anticoagulation (any indication)', None, [('Indication & duration documented', None), ('Dose: weight, CrCl & age', 'heparin band, LMWH renal, DOAC criteria'), ('Bleeding risk & interactions', 'antiplatelets, NSAIDs, CYP3A4/P-gp')]),
    ]
    colw3 = CW / 3
    for start in (0, 3):
        f.need(150)
        top = f.y; low = top
        for i, (title, extra, items) in enumerate(conds[start:start + 3]):
            x = M + i * colw3
            c.setFont('SansB', 7.2); c.setFillColor(DARK); c.drawString(x, top - 7, title)
            y = top - 18
            f.choice(x, y, 'Present?', ['Y', 'N'])
            y -= 11
            if extra:
                f.choice(x, y, extra, ['Y', 'N']); y -= 11
            y = f.checks(x, y - 2, items, colw3)
            low = min(low, y)
        f.y = low - 4

    f.section('Resp')
    f.row([('f', 'General', .3), ('c', 'Mode', .7, ['RA', 'NP', 'Oxymask', 'Optiflow', 'CPAP', 'BiPAP', 'IMV'])])
    f.row([('f', 'FiO₂ %', .18), ('f', 'Flow (L/min)', .2), ('f', 'Support (e.g. PS 10, rate 14)', .42), ('f', 'PEEP', .2)])
    f.row([('f', 'CXR', .34), ('f', 'Chest CT', .33), ('f', 'Chest tube', .33)])

    f.section('GI')
    f.row([('f', 'General', .4), ('c', 'Med route', .6, ['PO whole', 'PO crush', 'Wtd NG', 'Lg-bore NG', 'OG', 'PEG/J'])])
    f.row([('f', 'Labs (LFTs)', .34), ('f', 'BM', .2), ('f', 'BM date', .18), ('f', 'Imaging', .28)])

    f.section('GU')
    f.row([('f', 'General', .28), ('f', 'Current Cr', .18), ('f', 'Baseline Cr', .18), ('f', 'Urine output', .18), ('f', 'Balance', .18)])
    f.row([('f', 'Foley date', .2), ('c', 'HD', .14, ['Y', 'N']), ('c', 'Schedule', .36, ['MWF', 'TTS', 'Daily R/A']), ('c', 'PD', .12, ['Y', 'N']), ('f', 'Imaging', .18)])

    f.section('ID', 90)
    f.row([('f', 'WBC', .13), ('f', 'Tmax', .13), ('f', 'CRP', .13), ('f', 'PCT', .13), ('f', 'Other labs / imaging', .48)])
    f.row([('f', 'Antibiotics (drug, dose)', .6), ('f', 'Start', .18), ('f', 'ASO / stop', .22)])
    f.row([('f', 'Cultures (site, date, result)', .8), ('c', 'Pending', .2, ['Y', 'N'])])
    f.lines('', 1)
    f.row([('f', 'Assessment / plan', 1.0)])
    f.lines('', 1)

    f.section('POC (glycemic)')
    f.row([('f', 'POC trend', .3), ('f', 'A1C', .12), ('f', 'Therapy', .38), ('c', 'At target?', .2, ['Y', 'N'])])

    f.section('Hgb')
    f.row([('f', 'Current Hgb', .2), ('f', 'Baseline', .17), ('f', 'Iron studies', .25), ('f', 'Platelets', .18), ('f', 'TSH', .2)])
    f.row([('c', 'Treatment required?', .3, ['Y', 'N']), ('f', 'Planned treatment', .7)])

    f.section('TDM')
    f.row([('f', 'Agent', .25), ('f', 'Level', .15), ('f', 'Date / time', .2), ('f', 'Target', .15), ('f', 'Monitoring frequency', .25)])
    c.setFont('Sans', 6.3); c.setFillColor(GREY)
    c.drawString(M, f.y - 2, 'Agents in tracker: carbamazepine, cyclosporine, digoxin, gentamicin, levetiracetam, lithium, phenytoin, tacrolimus, valproic acid, vancomycin, voriconazole, other.')
    f.y -= 12

    f.section('Other')
    f.row([('c', 'Smoker', .2, ['Y', 'N']), ('c', 'NRT ordered (if smoker)', .35, ['Y', 'N']), ('c', 'Drug coverage', .45, ['Y', 'N'])])

    f.section('Home Medications / Medication Reconciliation', 120)
    f.table(['Home medication & dose', 'Current order', 'Continue / held / changed — reason'], [.36, .3, .34], 6)

    f.section('Barriers to D/C', 120)
    f.need(60)
    y = f.checks(M, f.y - 8, [('Med rec', 'home med list reconciled vs current orders'),
                              ('VTE prophylaxis', 'check bleeding/renal contraindication; document if held'),
                              ('Renal dosing verified', 'adjust for current CrCl'),
                              ('Antibiotic spectrum / indication still appropriate (if on antibiotics)', 'de-escalate per culture results')], CW)
    f.y = y
    f.need(85)
    f.sub('IV → PO conversion')
    f.table(['Drug / class', 'Comment (e.g. tolerating diet, switch when NGT out)'], [.4, .6], 3)
    c.setFont('Sans', 6.3); c.setFillColor(GREY)
    c.drawString(M, f.y - 2, 'Classes in tracker: PPI/H2 blocker, antiepileptic, antibiotic, analgesic/opioid, antihypertensive, furosemide, thyroid replacement, psychiatric, other.')
    f.y -= 10

    f.section('Follow-Up Tasks', 110)
    f.table(['Task', 'Due', 'Priority (routine / urgent)', 'Done'], [.55, .15, .2, .1], 6)

    # Pharmacist intervention log (same fields as the tracker's Log pop-up)
    f.section('Pharmacist Interventions', 200)
    c.setFont('Sans', 6.5); c.setFillColor(GREY)
    c.drawString(M, f.y - 2, 'Type: renal dose · start · stop/de-escalate · dose change · IV→PO · interaction · adverse effect · TDM · allergy · med rec · monitoring · formulary · education · other')
    c.drawString(M, f.y - 10, 'Outcome: A = accepted · AC = accepted with change · NA = not accepted · P = pending (follow up)')
    f.y -= 16
    f.table(['Date / time', 'Type', 'Drug', 'Recommendation', 'Outcome', 'Prescriber'], [.11, .13, .13, .4, .09, .14], 8, rowh=18)

    # Daily follow-up log
    f.section('Daily Follow-Up Log (one column per day)', 430)
    days = 6
    hdr = ['Item'] + ['Date: ______'] * days
    fr = [.28] + [.72 / days] * days
    items = ['Core review: med rec', 'Core review: VTE prophylaxis', 'Core review: renal dosing (CrCl)',
             'Infusions / titration changes', 'Neuro (GCS / RASS)', 'Rhythm / BP / edema', 'TnI / BNP / lactate',
             'GDMT checklist (HF / AF / ACS)', 'Resp mode / FiO₂', 'Cr / urine output / balance', 'K⁺ / Mg²⁺',
             'Antibiotics / cultures / ASO', 'POC glucose', 'Hgb / platelets', 'TDM level / next draw', 'IV → PO opportunities',
             'Follow-ups added', 'Initials of reviewer']
    f.need(14 + len(items) * 22)
    top = f.y
    c.setFillColor(LIGHT); c.rect(M, top - 12, CW, 12, stroke=0, fill=1)
    x = M
    c.setFillColor(DARK); c.setFont('SansB', 7)
    for h, fr_ in zip(hdr, fr):
        c.drawString(x + 3, top - 9, h); x += CW * fr_
    y = top - 12
    c.setFont('Sans', 7.2); c.setFillColor(black); c.setStrokeColor(LINE); c.setLineWidth(0.5)
    for it in items:
        c.drawString(M + 3, y - 14, it)
        y -= 22; c.line(M, y, W - M, y)
    x = M
    for fr_ in fr[:-1]:
        x += CW * fr_; c.line(x, top, x, y)
    c.rect(M, y, CW, top - y, stroke=1, fill=0)
    f.y = y - 10
    f.lines('Notes', 6)
    f.save()


if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else 'CCU_Patient_Workup_Form.pdf')
