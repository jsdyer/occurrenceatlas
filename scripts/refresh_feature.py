"""Keep CER incident numbers independent of TSB records."""
from feature_io import refresh
import csv
def collect(get,c):
    rows=[]
    with get('cer.csv',c['inputs'][0]).open(encoding='cp1252',newline='') as f:
        reader=csv.reader(f); header=next(reader)
        if header[0]!='Incident Number' or 'Province' not in header[4]:raise ValueError('CER columns changed')
        for r in reader:
            if not r or not r[0]:continue
            rows.append([r[0],r[4],r[13],r[3],r[5],r[1],r[6],r[10],r[16],r[17]])
    years=[r[2] for r in rows if r[2].isdigit()]
    return sorted(rows,key=lambda r:(r[2],r[0]),reverse=True),'CER reporting years '+min(years)+'–'+max(years)
if __name__=='__main__':refresh(collect)
