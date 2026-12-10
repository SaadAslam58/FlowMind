import sys, win32com.client.dynamic as dyn
src, pdf = sys.argv[1], sys.argv[2]
w = dyn.Dispatch("Word.Application")
w.Visible = False
w.DisplayAlerts = 0
try:
    d = w.Documents.Open(src, False, False)
    for i in range(1, d.TablesOfContents.Count + 1):
        d.TablesOfContents(i).Update()
    d.Fields.Update()
    for i in range(1, d.TablesOfContents.Count + 1):
        d.TablesOfContents(i).Update()
    d.Save()
    d.ExportAsFixedFormat(pdf, 17)
    print("pages", d.ComputeStatistics(2))
    d.Close(False)
finally:
    w.Quit()
