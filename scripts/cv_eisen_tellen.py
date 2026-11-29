# Telt per kernbegrip in hoeveel centrale examens het in het correctievoorschrift voorkomt (bedrijfseconomie havo/vwo, economie mavo).
# Lokaal, zonder Claude. Gebruik: python3 scripts/cv_eisen_tellen.py  (schrijft in Toetsconstructie/kennisbank)
import re,glob,os,sys,collections
import pathlib
D=str(pathlib.Path.home()/"Documents/Toetsconstructie/bronnen/.tekst")+"/"
BEGR={
"BECO":{
"Liquiditeit (current ratio, quick ratio)":r"current ratio|quick ratio|liquiditeit",
"Solvabiliteit":r"solvabiliteit",
"Rentabiliteit eigen vermogen (REV)":r"\bREV\b|rentabiliteit van het eigen vermogen",
"Rentabiliteit totaal vermogen (RTV)":r"\bRTV\b|rentabiliteit van het totale? vermogen",
"Break-evenafzet / -omzet":r"break[- ]?even",
"Kostprijs (vaste en variabele kosten)":r"kostprijs",
"Constante en variabele kosten":r"constante kosten|variabele kosten|vaste kosten",
"Afschrijving":r"afschrijving|afschrijven",
"Balans (activa, passiva)":r"\bbalans\b|activa|passiva",
"Eigen vermogen / vreemd vermogen":r"eigen vermogen|vreemd vermogen",
"Winst- en verliesrekening / resultaat":r"winst-? en verliesrekening|resultatenrekening|bedrijfsresultaat",
"Kasstroom / ontvangsten en uitgaven":r"kasstroom|ontvangsten|uitgaven",
"Liquiditeitsbegroting":r"liquiditeitsbegroting",
"Interest / rente":r"\binterest|\brente\b",
"Annuïteit / lening":r"annu[iï]teit|aflossing",
"Contante waarde / eindwaarde":r"contante waarde|eindwaarde",
"Netto contante waarde / investeringsselectie":r"netto contante waarde|investeringsselectie|terugverdientijd",
"Dividend / aandelen / emissie":r"dividend|aandeel|emissie",
"Obligaties":r"obligatie",
"Rechtsvorm (bv, nv, vof, eenmanszaak)":r"\bbv\b|\bnv\b|\bvof\b|eenmanszaak|rechtsvorm|aansprakelijk",
"Vennootschapsbelasting":r"vennootschapsbelasting",
"Inkomstenbelasting / box":r"inkomstenbelasting|\bbox [123]",
"Btw":r"\bbtw\b|omzetbelasting",
"Marketing (marketingmix, 4 P's, doelgroep)":r"marketingmix|doelgroep|positionering|marketing",
"Marktonderzoek":r"marktonderzoek|steekproef",
"Prijselasticiteit":r"elastic",
"Personeel (loonkosten, arbeidsovereenkomst)":r"loonkosten|arbeidsovereenkomst|cao|personeel",
"Organisatiestructuur":r"organisatie(structuur|schema)|lijnorganisatie|span of control",
"Voorraad":r"voorraad",
"Hypotheek":r"hypotheek",
"Sparen en beleggen / risico":r"beleggen|spreiden|risico",
"Inflatie / koopkracht":r"inflatie|koopkracht",
"Verschillenanalyse (prijs- en efficiencyverschil)":r"prijsverschil|efficiencyverschil|verschillenanalyse",
"Brutowinst / omzet":r"brutowinst|\bomzet\b",
},
"MAVO_ECO":{
"Inkomen (bruto, netto, primair, secundair)":r"bruto ?inkomen|netto ?inkomen|primair inkomen|secundair inkomen",
"Belasting (loonheffing, btw, accijns)":r"belasting|loonheffing|\bbtw\b|accijns",
"Premies en sociale zekerheid / uitkering":r"premie|uitkering|sociale zekerheid|toeslag",
"Inflatie / koopkracht / indexcijfer":r"inflatie|koopkracht|indexcijfer|prijspeil",
"Sparen en lenen / rente":r"sparen|lenen|lening|\brente\b",
"Budget / begroting":r"budget|begroting",
"Vraag en aanbod / evenwichtsprijs":r"vraag en aanbod|evenwichtsprijs|vraaglijn|aanbodlijn|aanbod",
"Marktvormen / concurrentie":r"concurrentie|monopolie|oligopolie|marktvorm",
"Omzet, kosten en winst":r"\bomzet\b|\bwinst\b|kosten",
"Productiefactoren":r"productiefactor",
"Arbeidsproductiviteit":r"arbeidsproductiviteit",
"Werkloosheid / beroepsbevolking":r"werkloos|beroepsbevolking",
"Economische groei / bbp":r"economische groei|\bbbp\b|bruto binnenlands",
"Conjunctuur":r"conjunctuur|hoogconjunctuur|laagconjunctuur",
"Overheid: begroting, tekort, schuld":r"overheidstekort|staatsschuld|begrotingstekort|overheidsuitgaven|collectieve",
"Collectieve goederen / overheidstaken":r"collectieve goederen|collectief goed",
"Import / export / handel":r"\bimport|\bexport|handelsbalans|internationale handel",
"Wisselkoers / euro":r"wisselkoers|\bkoers\b",
"Ontwikkelingslanden / ontwikkelingshulp":r"ontwikkelingsland|ontwikkelingshulp",
"Welvaart / milieu / duurzaamheid":r"welvaart|milieu|duurza",
"Consumentengedrag / behoeften":r"behoefte|consument",
"Inkomensverdeling / nivellering":r"inkomensverdeling|nivellering|inkomensverschil",
"Procenten / procentpunt":r"procentpunt",
"Arbeidsmarkt / cao / minimumloon":r"\bcao\b|minimumloon|arbeidsmarkt|vakbond",
"Vergrijzing / pensioen / AOW":r"vergrijzing|pensioen|\baow\b",
},
}
ALG={"Uitleg/berekening ontbreekt: 0 punten":r"(geen|0) scorepunt|indien .*ontbreekt",
"Alleen eerste antwoord(en) telt/tellen":r"alleen het eerste|eerste (twee|drie) ",
"Conclusie vereist":r"conclusie",
"Rekenfout/doorwerkfout":r"rekenfout|doorwerk|consequent",
"Eenheid / afronding":r"afrond|eenheid|procentpunt"}
def bestanden(vak,niv):
    for f in sorted(glob.glob(D+"*")):
        m=re.search(rf"_02_EXAMENCONTEXT_{niv}_{vak}_(\d{{4}})_TIJDVAK_(\d)_(CORREC|CORECT)",f)
        if m: yield m.group(1)+"-"+m.group(2),open(f,encoding="utf-8",errors="ignore").read()
def vragen(t):
    delen=re.split(r"(?m)^\s*(\d{1,2})\s+maximumscore\s+(\d)",t)
    out=[]
    for i in range(1,len(delen)-2,3):
        out.append((int(delen[i]),int(delen[i+1]),delen[i+2][:1500]))
    return out
def maak(vak,niv,naam,label):
    ex=sorted(bestanden(vak,niv)); N=len(ex)
    begr=BEGR["BECO" if vak=="BECO" else "MAVO_ECO"]
    freq=collections.Counter(); refs=collections.defaultdict(list); vb={}
    alg=collections.Counter()
    for code,t in ex:
        vs=vragen(t); gezien=set()
        for nr,mx,body in vs:
            low=body.lower()
            for b,rx in begr.items():
                if re.search(rx,low,re.I):
                    if b not in gezien: freq[b]+=1; gezien.add(b)
                    refs[b].append(f"{code} v{nr}")
                    if b not in vb or len(vb[b])<2:
                        zin=next((re.sub(r"\s+"," ",z).strip() for z in re.split(r"\n\s*\n|\n(?=\s*[•\-–])|\n(?=[A-Z(])",body) if re.search(rx,z,re.I) and 25<len(z.strip())<260),None)
                        if zin: vb.setdefault(b,[]).append(f"{zin} ({code} v{nr})")
            for a,rx in ALG.items():
                if re.search(rx,body,re.I): alg[a]+=1
    L=[f"CV-EISEN PER KERNBEGRIP - {label} ({N} centrale examens, {ex[0][0][:4]}-{ex[-1][0][:4]})",
       "Automatisch geteld uit de correctievoorschriften (tekstcache op de Mac): per begrip in hoeveel examens het in een CV-antwoord voorkomt,",
       "met letterlijke voorbeeldzinnen uit het CV en vraagverwijzingen. Telling met trefwoorden: controleer twijfelgevallen in het CV zelf.",
       "Examens: "+", ".join(c for c,_ in ex),""]
    for kop,ondergrens,bovengrens in (("ZEER VAAK (in meer dan de helft van de examens)",N/2+0.01,99),("REGELMATIG",N/4,N/2),("SOMS",1,N/4-0.01)):
        rij=[b for b in begr if ondergrens<=freq[b]<=bovengrens]
        if not rij: continue
        L.append(kop)
        for b in sorted(rij,key=lambda b:-freq[b]):
            L.append(f"- {b}: {freq[b]}/{N} examens, {len(refs[b])} vragen. Bijv. {', '.join(refs[b][-4:][::-1])}")
            for z in vb.get(b,[]): L.append(f"    CV: \"{z}\"")
        L.append("")
    L.append("TERUGKERENDE CV-REGELS (aantal vragen waarin dit in het CV staat)")
    for a,c in alg.most_common(): L.append(f"- {a}: {c} vragen")
    return "\n".join(L)+"\n"
for vak,niv,pad,label in [("BECO","HAVO","bedrijfseconomie/havo/02_EXAMENCONTEXT_HAVO_BECO_KERNBEGRIPPEN_CV_EISEN.txt","BEDRIJFSECONOMIE HAVO"),
                          ("BECO","VWO","bedrijfseconomie/vwo/02_EXAMENCONTEXT_VWO_BECO_KERNBEGRIPPEN_CV_EISEN.txt","BEDRIJFSECONOMIE VWO"),
                          ("ECO","MAVO","economie/mavo/02_EXAMENCONTEXT_MAVO_ECO_KERNBEGRIPPEN_CV_EISEN.txt","ECONOMIE MAVO (GL/TL)")]:
    s=maak(vak,niv,pad,label); p=str(pathlib.Path.home()/"Documents/Toetsconstructie/kennisbank"/pad); open(p,"w").write(s); print(p,len(s))
