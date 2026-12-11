$ErrorActionPreference = "Stop"
$docxPath = "C:\Users\Nikita\.gemini\antigravity\scratch\securebooking-lab6\Отчёт_ЛР6_Аксак_434701.docx"
$pdfPath  = "C:\Users\Nikita\.gemini\antigravity\scratch\securebooking-lab6\Отчёт_ЛР6_Аксак_434701.pdf"

$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open($docxPath)
    $doc.AutoHyphenation = $false
    $doc.Repaginate()
    foreach ($toc in $doc.TablesOfContents) {
        $toc.Update()
    }
    $doc.Fields.Update() | Out-Null
    $doc.Repaginate()
    foreach ($toc in $doc.TablesOfContents) {
        $toc.Update()
    }
    $doc.Save()
    $doc.SaveAs2($pdfPath, 17)
    $pages = $doc.ComputeStatistics(2)
    Write-Host "Updated TOC and exported PDF. Total pages: $pages"
    $doc.Close()
} finally {
    $word.Quit()
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($word) | Out-Null
}
