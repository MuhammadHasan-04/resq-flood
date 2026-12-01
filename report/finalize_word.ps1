# Opens the generated report in Word, fills the table of contents and the lists of figures and tables,
# saves it, and exports a PDF next to it.   powershell -File report\finalize_word.ps1
param([string]$Docx = "$PSScriptRoot\ResQFlood_FYP1_Final_Report.docx")
$pdf = [IO.Path]::ChangeExtension($Docx, ".pdf")
$w = New-Object -ComObject Word.Application
$w.Visible = $false
$w.DisplayAlerts = 0
try {
  $d = $w.Documents.Open($Docx, $false, $false, $false)
  $d.Repaginate()
  foreach ($t in $d.TablesOfContents) { $t.Update() }
  $d.Fields.Update() | Out-Null
  $d.Repaginate()
  foreach ($t in $d.TablesOfContents) { $t.Update() }   # second pass: page numbers after the lists were filled
  $pages = $d.ComputeStatistics(2)
  $d.Save()
  $d.ExportAsFixedFormat($pdf, 17, $false, 0)          # 17 = PDF, optimise for print
  $d.Close(0)
  "pages: $pages"
  "saved: $Docx"
  "pdf:   $pdf"
} catch { "ERROR: " + $_.Exception.Message } finally { $w.Quit() }
