import urllib.request,urllib.parse,http.cookiejar,re,html,time
U='https://idfg.idaho.gov/ifwis/'
def sess():
    o=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar())); o.addheaders=[('User-Agent','Mozilla/5.0 (Kype fishing map; https://isaiahroeber.github.io/fishing/)')]; return o
def export(o,url,btn):
    b=o.open(url,timeout=300).read().decode('utf8','ignore'); d={}
    for t in re.findall(r'<input[^>]*>',b):
        n=re.search(r'name="([^"]+)"',t); ty=re.search(r'type="([^"]+)"',t); v=re.search(r'value="([^"]*)"',t)
        if not n: continue
        if (ty and ty.group(1).lower()in('submit','image','button','checkbox','radio')): 
            if re.search(btn,n.group(1)): d[n.group(1)]=html.unescape(v.group(1)) if v else ''
            continue
        d[html.unescape(n.group(1))]=html.unescape(v.group(1)) if v else ''
    act=re.search(r'<form[^>]*action="([^"]+)"',b); a=urllib.parse.urljoin(url,html.unescape(act.group(1))) if act else url
    r=o.open(a,data=urllib.parse.urlencode(d).encode(),timeout=600); x=r.read(); return x,r.headers.get('content-type'),r.headers.get('content-disposition'),len(b),[k for k in d if re.search(btn,k)]
if __name__=='__main__':
    o=sess()
    for u,btn in ((U+'LakeSurvey/Reports/LakeSurveyReport.aspx?eLakeName=Alidade+Lake','RptCSV$'),(U+'LakeSurvey/Reports/LakeSurveyReport.aspx?eYear=2019','RptCSV$'),(U+'streamreports/multisurvey/StreamSurveyMultipleReport.aspx?eStream=Big+Wood+River','ReportCSV$'),(U+'streamreports/multisurvey/StreamSurveyMultipleReport.aspx?eYear=2019','ReportCSV$')):
        t=time.time()
        try: x,ct,cd,n,k=export(o,u,btn); print(u[-60:],ct,cd,n,k,len(x),round(time.time()-t),x[:500])
        except Exception as e: print(u[-60:],repr(e)[:200],round(time.time()-t))
