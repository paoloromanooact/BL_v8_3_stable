from pathlib import Path
import csv
import argparse
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image

parser=argparse.ArgumentParser()
parser.add_argument('--data', type=Path, required=True)
parser.add_argument('--figures', type=Path, required=True)
parser.add_argument('--output', type=Path, required=True)
args=parser.parse_args()
p=args.data
for suffix,file in [('','DejaVuSans.ttf'),('Bold','DejaVuSans-Bold.ttf')]:
    pdfmetrics.registerFont(TTFont('DVS'+suffix,'/usr/share/fonts/truetype/dejavu/'+file))
pdfmetrics.registerFontFamily('DVS',normal='DVS',bold='DVSBold')
styles=getSampleStyleSheet()
for name in ['Normal','Title','Heading1','Heading2']:
    styles[name].fontName='DVS' if name=='Normal' else 'DVSBold'
styles['Normal'].fontSize=10
styles['Normal'].leading=15
styles['Title'].fontSize=18
styles['Title'].leading=22
styles['Heading1'].fontSize=13
styles['Heading1'].leading=17
styles.add(ParagraphStyle(name='Tab',fontName='DVS',fontSize=7.1,leading=9.0))
styles.add(ParagraphStyle(name='TabH',fontName='DVSBold',fontSize=7.1,leading=9.0,alignment=TA_CENTER))
styles.add(ParagraphStyle(name='Caption2',fontName='DVS',fontSize=8.5,leading=12))

def para(txt,style='Normal'): return Paragraph(txt,styles[style])

def footer(c,d):
    c.setFont('DVS',8); c.setFillColor(colors.HexColor('#536475'))
    c.drawString(40,25,'Progetto BL–HMI · Nota di aprile 2026 · Analisi descrittiva post hoc del 23 dicembre 2026')
    c.drawRightString(A4[0]-40,25,str(d.page))

s=[para('Equazione (8) — probabilità della forma dinamica e tempo di memoria τ','Title'),para('Appendice al resoconto BL–HMI del 23 dicembre 2026, riconteggio indipendente Codex delle griglie prodotte da Claude.'),Spacer(1,10),para('1. Stimandi e formule della nota','Heading1'),para('Le eq. (1) e (2) descrivono il quenching di sola ampiezza e quello dinamico. La domanda osservativa dell’eq. (8) è formulata con l’efficienza della sorgente BL delle eq. (9) e (13), il proxy T e la derivata Ṫ delle eq. (5), (15)–(16). Nel fit M1 il denominatore è 1 + a(T/s)², nel fit M2 è 1 + a[(T/s)² + (τṪ/s)²]. M0 corrisponde a = 0. La quantità χ delle eq. (4) e (17) richiede la normalizzazione appropriata di T e la corrispondenza del proxy al campo toroidale.'),Spacer(1,8),para('<b>Supporto nominale BIC per τ.</b> R(τ) = exp[−(BIC<sub>M2</sub>(τ) − min BIC<sub>M2</sub>)/2]. Il minimo numerico è a 0 giorni nella griglia 0–3000; quattordici profili sono completamente piatti. M0 ha BIC minore in tutti i 30 confronti. Il resoconto § 6.4 contiene i profili e i rapporti di supporto per tutti i T.'),Spacer(1,8),para('<b>Posteriore di τ nella forma M2.</b> p(τ | y, M2) ∝ p(τ) ∫ L(y | c, τ)p(c) dc. Si integra sul calo d’ampiezza c con prior uniforme 0–0,5 e prior log-uniforme di τ su 0,1–5 anni. Il prior di τ ha mediana 0,707 anni, intervallo centrale 90% 0,122–4,11 anni e P(τ &gt; 1 anno) = 41,14%. La Tabella 1 riporta la posteriore per ogni T.'),Spacer(1,8),para('<b>Probabilità della forma dinamica.</b> P(M<sub>k</sub> | y) = Z<sub>k</sub>π<sub>k</sub> / Σ<sub>j</sub> Z<sub>j</sub>π<sub>j</sub>, con Z evidenza integrata; nel confronto diretto fra M1 e M2, P(M2 | y, M1 o M2) = BF₂₁/(1 + BF₂₁) con uguali prior dei due modelli. Fra tre modelli, π<sub>k</sub> = 1/3. Sono stimandi distinti dalla distribuzione di τ sotto M2.'),Spacer(1,8),para('2. Risultato osservativo dell’estensione','Heading1'),para('Il maggiore sostegno a M2 viene dal Bφ vettoriale pilota (822 regioni/63 CR e 108 celle/62 CR): P(M2 | y) = 59,6% e 49,8%; P(M2 | y, M1 o M2) = 73,8% e 64,6%. I BF₂₁ sono 2,82 e 1,83. Nel pilota il criterio magnetico di orientazione fallisce nel ciclo 24 (0/20 centri validi, contro 20/20 nel ciclo 25). Per gli altri 14 proxy le probabilità di M2 sono 19,2–36,0% fra tre modelli e 40,3–55,9% fra M1 e M2. L’estensione usa risposta HMI, covarianza fissata e prior del passo A senza calibrazione per ogni nuovo T.'),Spacer(1,8),para('Il riconteggio delle 30 griglie su 360 combinazioni di prior riproduce le probabilità, i fattori di Bayes e le statistiche di τ con scarto massimo 1,1×10⁻¹². Il raddoppio di risoluzione per Bφ e aree dà scarti massimi di log₁₀ BF rispettivamente 0,00342 e 0,00076. Le cifre sono condizionate al modello, al campione e ai prior. R1 e C2 condividono osservazioni.'),PageBreak(),para('Tabella 1. Probabilità e posteriore di τ per ogni T (eq. 1–2, 8, 15–17)','Heading1'),para('Prior primari. P₂ = P(M2 | y) fra tre modelli; P₂|Q = P(M2 | y, M1 o M2); τ anni: mediana [intervallo credibile centrale al 90%]; p₁ = P(τ &gt; 1 anno | y, M2). R1: regioni HMI; C2: celle CR × emisfero.','Caption2')]
rows=list(csv.DictReader((p/'A_ALL_T_RECOUNT_PROBABILITIES.csv').open()))
primary=[x for x in rows if x['prior_c']==x['prior_tau']=='primary']
versions=list(dict.fromkeys(x['version'] for x in primary))
labels=['01 SSN mensile','01b SSN segno dopo SG','01c SSN alle CR','02 SSN per CR','03 Bᵣ HMI mascherato','04 Bᵣ senza maschera','04b Bᵣ − minimo','05 Bᵣ MDI+HMI','06 Bᵣ MDI+HMI soglia','07 T<sub>syn</sub> diretto','07b T<sub>syn</sub> integrale','08 SHARP giornaliero','09 Aree','10 Bφ vettoriale pilota','11 SIGNED globale']
headers=[['T','R1','','','','C2','','',''],['','P₂','P₂|Q','τ [90%]','p₁','P₂','P₂|Q','τ [90%]','p₁']]
table=[[para(x,'TabH') for x in row] for row in headers]
fmt=lambda v:f'{float(v):.2f}'.replace('.',',')
pct=lambda v:f'{100*float(v):.1f}%'.replace('.',',')
for v,label in zip(versions,labels):
    line=[para(label,'Tab')]
    for lev in ['R1','C2']:
        x=next(x for x in primary if x['version']==v and x['level']==lev)
        line.extend(para(q,'Tab') for q in [pct(x['P_M2']),pct(x['P_M2_given_quenching']),f"{fmt(x['median_tau_years'])}<br/>[{fmt(x['q05_tau_years'])}; {fmt(x['q95_tau_years'])}]",pct(x['P_tau_gt_1yr_given_M2'])])
    table.append(line)
t=Table(table,colWidths=[103,40,41,70,42,40,41,70,42],repeatRows=2)
t.setStyle(TableStyle([('SPAN',(1,0),(4,0)),('SPAN',(5,0),(8,0)),('SPAN',(0,0),(0,1)),('BACKGROUND',(0,0),(-1,1),colors.HexColor('#e5edf3')),('ROWBACKGROUNDS',(0,2),(-1,-1),[colors.white,colors.HexColor('#f2f5f8')]),('GRID',(0,0),(-1,-1),.3,colors.HexColor('#aab7bf')),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4),('LEFTPADDING',(0,0),(-1,-1),3),('RIGHTPADDING',(0,0),(-1,-1),3)]))
s.extend([Spacer(1,10),t,Spacer(1,12),para('Fonti: results/EQ8_A_ALL_T/GRIDS.json e A_ALL_T_RECOUNT_PROBABILITIES.csv, A_ALL_T_POSTERIOR_DENSITIES.csv (anche prior alternativi). T4 e T5 mostrano rispettivamente le posteriori marginali e il confronto M2 nei due insiemi di modelli.','Caption2'),PageBreak()])
for title,file,caption,w,h in [
    ('Figura T4. Posteriore di τ per tutti i T (eq. 2, 4, 8, 15–17)','T4_posteriore_tau_tutti_T.png','Prior primario log-uniforme (punteggiato); densità in log₁₀ τ, condizionate a M2.',505,620),
    ('Figura T5. Probabilità della forma dinamica (eq. 1–2, 8)','T5_probabilita_forma_dinamica_tutti_T.png','Confronti bayesiani con gli stessi prior dei parametri. Le probabilità si riferiscono alla risposta HMI.',505,620)]:
    if title.startswith('Figura T5'): s.append(PageBreak())
    s.append(para(title,'Heading1'))
    im=Image(str(args.figures/file)); ratio=min(w/im.imageWidth,h/im.imageHeight); im.drawWidth=im.imageWidth*ratio; im.drawHeight=im.imageHeight*ratio
    s.extend([im,Spacer(1,8),para(caption,'Caption2')])
SimpleDocTemplate(str(args.output),pagesize=A4,leftMargin=40,rightMargin=40,topMargin=37,bottomMargin=40).build(s,onFirstPage=footer,onLaterPages=footer)
