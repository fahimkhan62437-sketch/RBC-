#!/usr/bin/env python3
"""Convert the RBC Excel workbook to a private, app-importable JSON file.

Usage: python3 scripts/import-workbook.py /path/to/24.xlsx /path/to/rbc-import.json
The generated JSON contains operational records only; the ambiguous `sheet 2` is
preserved under migrationMeta.unmapped for manual review and is not auto-imported.
"""
import json, sys, re
from datetime import datetime, date
from pathlib import Path
from openpyxl import load_workbook


def clean(v):
    if v is None: return ''
    if isinstance(v, (datetime, date)): return v.strftime('%Y-%m-%d')
    if isinstance(v, float) and v.is_integer(): return int(v)
    return str(v).strip()

def n(v):
    if isinstance(v, (int,float)): return max(0, float(v))
    s=clean(v).replace(',', '').replace('٬','')
    try: return max(0, float(s)) if s else 0
    except Exception: return 0

def norm(v): return re.sub(r'[^a-z0-9آ-ی]+','',clean(v).lower())

def header_row(ws, required):
    for r in range(1, min(ws.max_row, 15)+1):
        vals=[norm(x.value) for x in ws[r]]
        if all(any(norm(x)==norm(req) or norm(req) in norm(x) for x in vals) for req in required): return r
    return None

def row_dict(ws, r):
    return {clean(ws.cell(r,c).value): ws.cell(r,c).value for c in range(1,ws.max_column+1) if clean(ws.cell(r,c).value)}

def col(d, *names):
    for k,v in d.items():
        nk=norm(k)
        if any(norm(x) in nk for x in names): return v
    return ''

def uid(prefix, value): return prefix+'-'+re.sub(r'[^0-9a-zA-Zآ-ی]+','-',clean(value)).strip('-')[:60] or prefix+'-unknown'

def main(src, dest):
    wb=load_workbook(src, data_only=True)
    sheet_by_name={clean(ws.title):ws for ws in wb.worksheets}
    def get_sheet(name):
        return sheet_by_name.get(name) or next((ws for title,ws in sheet_by_name.items() if norm(title)==norm(name)), None)
    customers, products, sales, payments, expenses, prior, materials=[] ,[],[],[],[],[],[]
    customer_by_name={}; product_by_name={}
    def customer(name, address=''):
        name=clean(name) or 'مشتری نامشخص'
        if name not in customer_by_name:
            cid=uid('cust',name); customer_by_name[name]=cid
            customers.append({'id':cid,'name':name,'phone':'','address':clean(address),'createdAt':0})
        elif address:
            for x in customers:
                if x['id']==customer_by_name[name] and not x.get('address'): x['address']=clean(address)
        return customer_by_name[name]
    def product(name, unit='عدد'):
        name=clean(name) or 'جنس نامشخص'
        if name not in product_by_name:
            pid=uid('prod',name); product_by_name[name]=pid
            products.append({'id':pid,'name':name,'unit':clean(unit) or 'عدد','price':0,'createdAt':0})
        return product_by_name[name]
    ws=get_sheet('بل فروشات')
    invoice_seen=set()
    previous_no=None
    invoice_cycle=0
    if ws:
        h=header_row(ws,['CUSTOMER','TOTAL'])
        if h:
            headers=[clean(ws.cell(h,c).value) for c in range(1,ws.max_column+1)]
            dimensions=[x for x in headers if re.search(r'\d+\s*[x*]\s*\d+',x)]
            for r in range(h+1,ws.max_row+1):
                d={headers[c-1]:ws.cell(r,c).value for c in range(1,ws.max_column+1)}
                name=clean(col(d,'CUSTOMER')); total=n(col(d,'TOTAL')); datev=clean(col(d,'DATE')); raw_no=clean(col(d,'NO'))
                if not raw_no or (not name and not total): continue
                cid=customer(name); items=[]
                for dim in dimensions:
                    q=n(d.get(dim));
                    if q: items.append({'productId':product(dim,'عدد'),'product_name':dim,'category':clean(col(d,'CATEGORY')),'qty':q,'unit':'عدد','price':total/q if total and len(dimensions)==1 else 0,'line_total':0})
                if not items: items=[{'productId':product('فروش متفرقه'),'product_name':'فروش متفرقه','category':clean(col(d,'CATEGORY')),'qty':n(col(d,'Q')) or 1,'unit':'عدد','price':total,'line_total':total}]
                if items and sum(n(x.get('line_total')) for x in items)==0:
                    remaining=total
                    for i,x in enumerate(items):
                        x['line_total']=round(total/len(items),2) if i<len(items)-1 else round(remaining,2); remaining-=x['line_total']
                sid=uid('sale',f"{col(d,'NO')}-{name}-{datev}-{r}")
                numeric_no=n(raw_no)
                if previous_no is not None and numeric_no < previous_no:
                    invoice_cycle += 1
                previous_no=numeric_no
                invoice_group='F' if invoice_cycle==0 else 'S'
                prefix='RBC-'+invoice_group
                source_invoice=(prefix+'-'+str(int(numeric_no))) if numeric_no else (prefix+'-XLS-'+str(r))
                invoice_no=source_invoice
                if invoice_no in invoice_seen:
                    base='XLS-'+invoice_no; invoice_no=base; suffix=2
                    while invoice_no in invoice_seen:
                        invoice_no=f'{base}-{suffix}'; suffix+=1
                invoice_seen.add(invoice_no)
                sales.append({'id':sid,'invoiceNo':invoice_no,'sourceInvoiceNo':source_invoice,'invoiceGroup':invoice_group,'customerId':cid,'date':datev or '2024-05-25','items':items,'subtotal':total,'discount':0,'total':total,'createdAt':0,'migratedFrom':'بل فروشات','importOrder':r})
                paid=n(col(d,'PAID'))
                if paid: payments.append({'id':uid('pay',sid),'invoiceId':sid,'customerId':cid,'amount':paid,'date':datev or '2024-05-25','note':'پرداخت واردشده از Excel','createdAt':0})
    ws=get_sheet('قرض')
    if ws:
        h=header_row(ws,['CUSTOMER','UNPAID'])
        if h:
            headers=[clean(ws.cell(h,c).value) for c in range(1,ws.max_column+1)]
            for r in range(h+1,ws.max_row+1):
                d={headers[c-1]:ws.cell(r,c).value for c in range(1,ws.max_column+1)}; name=clean(col(d,'CUSTOMER')); amount=n(col(d,'UNPAID'))
                if name and amount: prior.append({'id':uid('debt',f'{name}-{r}'),'customerId':customer(name,col(d,'ADDRESS')),'amount':amount,'date':'2024-05-25','note':'مانده واردشده از Excel','createdAt':0})
    ws=get_sheet('مصرف')
    if ws:
        h=header_row(ws,['DESCRIPTION','AMOUNT'])
        if h:
            headers=[clean(ws.cell(h,c).value) for c in range(1,ws.max_column+1)]
            for r in range(h+1,ws.max_row+1):
                d={headers[c-1]:ws.cell(r,c).value for c in range(1,ws.max_column+1)}; desc=clean(col(d,'DESCRIPTION')); amount=n(col(d,'AMOUNT'))
                if desc and amount: expenses.append({'id':uid('expense',r),'name':desc,'description':desc,'amount':amount,'date':clean(col(d,'DATE')) or '2024-05-25','createdAt':0})
    for sheet in ['مواد خام و پخته','ماشینری']:
        ws=get_sheet(sheet)
        if not ws: continue
        h=header_row(ws,['ITEM' if sheet.startswith('مواد') else 'DESCRIPTION'])
        if not h: continue
        headers=[clean(ws.cell(h,c).value) for c in range(1,ws.max_column+1)]
        for r in range(h+1,ws.max_row+1):
            d={headers[c-1]:ws.cell(r,c).value for c in range(1,ws.max_column+1)}; name=clean(col(d,'ITEM','DESCRIPTION'))
            if name: materials.append({'id':uid('mat',f'{sheet}-{r}'),'name':name,'unit':clean(col(d,'UNIT')) or 'عدد','price':n(col(d,'UNIT PRICE','BASE PRICE')),'quantity':n(col(d,'QUANTITY','QAUNTITY')),'note':clean(col(d,'REMARK')),'createdAt':0})
    finance={"cashPrev":0,"cashCur":0,"debtPrev":0,"debtCurOverride":None}
    if get_sheet('sheet1'):
        ws=get_sheet('sheet1'); vals=[ws.cell(4,c).value for c in range(1,6)]
        finance.update({'cashPrev':n(vals[4]),'debtPrev':n(vals[3])})
    unmapped=[]
    if get_sheet('sheet 2'):
        ws=get_sheet('sheet 2'); unmapped=[[clean(ws.cell(r,c).value) for c in range(1,ws.max_column+1) if ws.cell(r,c).value is not None] for r in range(1,ws.max_row+1)]
    out={'importVersion':1,'sourceWorkbook':Path(src).name,'customers':customers,'products':products,'sales':sales,'payments':payments,'expenses':expenses,'priorDebts':[],'materials':materials,'financeVars':finance,'migrationMeta':{'unmappedSheet2':unmapped,'warnings':['شیت قرض عمداً وارد نشده است. تصفیه گزارش است و sheet 2 نیز برای نگاشت دستی نگه‌داری شده.']}}
    Path(dest).write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'customers':len(customers),'products':len(products),'sales':len(sales),'payments':len(payments),'priorDebts':len(prior),'expenses':len(expenses),'materials':len(materials),'unmappedSheet2Rows':len(unmapped),'output':dest},ensure_ascii=False))

if __name__=='__main__':
    if len(sys.argv)!=3: raise SystemExit('Usage: import-workbook.py input.xlsx output.json')
    main(sys.argv[1],sys.argv[2])
