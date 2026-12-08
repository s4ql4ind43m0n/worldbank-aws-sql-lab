# Publishes five case-study reports to the "Case Studies" folder on Power BI Report Server.
$api = 'http://localhost/Reports/api/v2.0'
$tpl = @'
<Report xmlns="http://schemas.microsoft.com/sqlserver/reporting/2010/01/reportdefinition">
<DataSources><DataSource Name="DW"><ConnectionProperties><DataProvider>SQL</DataProvider>
<ConnectString>Data Source=localhost;Initial Catalog=WorldBankDW</ConnectString>
<IntegratedSecurity>true</IntegratedSecurity></ConnectionProperties></DataSource></DataSources>
<DataSets><DataSet Name="Years"><Query><DataSourceName>DW</DataSourceName>
<CommandText>SELECT DISTINCT data_year FROM dw.fact_indicator ORDER BY data_year DESC</CommandText></Query>
<Fields><Field Name="data_year"><DataField>data_year</DataField></Field></Fields></DataSet>
<DataSet Name="D"><Query><DataSourceName>DW</DataSourceName>
<QueryParameters><QueryParameter Name="@y"><Value>=Parameters!Year.Value</Value></QueryParameter></QueryParameters>
<CommandText>__SQL__</CommandText></Query><Fields>
<Field Name="label"><DataField>label</DataField></Field>
<Field Name="v1"><DataField>v1</DataField></Field><Field Name="v2"><DataField>v2</DataField></Field>
<Field Name="v3"><DataField>v3</DataField></Field><Field Name="v4"><DataField>v4</DataField></Field>
</Fields></DataSet></DataSets>
<ReportParameters><ReportParameter Name="Year"><DataType>Integer</DataType>
<DefaultValue><Values><Value>2024</Value></Values></DefaultValue><Prompt>Year</Prompt>
<ValidValues><DataSetReference><DataSetName>Years</DataSetName><ValueField>data_year</ValueField>
<LabelField>data_year</LabelField></DataSetReference></ValidValues></ReportParameter></ReportParameters>
<ReportSections><ReportSection><Body><ReportItems>
<Textbox Name="title"><Paragraphs><Paragraph><TextRuns><TextRun><Value>__TITLE__</Value>
<Style><FontSize>16pt</FontSize><FontWeight>Bold</FontWeight></Style></TextRun></TextRuns></Paragraph>
<Paragraph><TextRuns><TextRun><Value>__NOTE__</Value></TextRun></TextRuns></Paragraph></Paragraphs>
<Height>0.8in</Height><Width>7.2in</Width></Textbox>
<Chart Name="c"><ChartCategoryHierarchy><ChartMembers><ChartMember>
<Group Name="g"><GroupExpressions><GroupExpression>=Fields!label.Value</GroupExpression></GroupExpressions></Group>
<Label>=Fields!label.Value</Label></ChartMember></ChartMembers></ChartCategoryHierarchy>
<ChartSeriesHierarchy><ChartMembers><ChartMember><Label>value</Label></ChartMember></ChartMembers></ChartSeriesHierarchy>
<ChartData><ChartSeriesCollection><ChartSeries Name="s"><ChartDataPoints><ChartDataPoint>
<ChartDataPointValues><Y>=Sum(Fields!v__C__.Value)</Y></ChartDataPointValues>
</ChartDataPoint></ChartDataPoints><Type>Column</Type></ChartSeries></ChartSeriesCollection></ChartData>
<ChartAreas><ChartArea Name="Default"><ChartCategoryAxes><ChartAxis Name="Primary"><Interval>1</Interval></ChartAxis>
</ChartCategoryAxes><ChartValueAxes><ChartAxis Name="Primary" /></ChartValueAxes></ChartArea></ChartAreas>
<DataSetName>D</DataSetName><Top>0.9in</Top><Height>3.2in</Height><Width>7.2in</Width></Chart>
<Tablix Name="t"><TablixBody><TablixColumns><TablixColumn><Width>2.4in</Width></TablixColumn>
<TablixColumn><Width>1.2in</Width></TablixColumn><TablixColumn><Width>1.2in</Width></TablixColumn>
<TablixColumn><Width>1.2in</Width></TablixColumn><TablixColumn><Width>1.2in</Width></TablixColumn>
</TablixColumns><TablixRows>__ROWS__</TablixRows></TablixBody>
<TablixColumnHierarchy><TablixMembers><TablixMember /><TablixMember /><TablixMember /><TablixMember />
<TablixMember /></TablixMembers></TablixColumnHierarchy>
<TablixRowHierarchy><TablixMembers><TablixMember><KeepWithGroup>After</KeepWithGroup></TablixMember>
<TablixMember><Group Name="Details" /></TablixMember></TablixMembers></TablixRowHierarchy>
<DataSetName>D</DataSetName><Top>4.2in</Top><Height>0.5in</Height><Width>7.2in</Width></Tablix>
</ReportItems><Height>4.8in</Height></Body><Width>7.3in</Width><Page /></ReportSection></ReportSections>
</Report>
'@
function Esc($s) { [Security.SecurityElement]::Escape($s) }
function Cell($n, $v, $f) { "<TablixCell><CellContents><Textbox Name='$n'><Paragraphs><Paragraph><TextRuns><TextRun><Value>$v</Value><Style><Format>$f</Format></Style></TextRun></TextRuns></Paragraph></Paragraphs><Style><Border><Style>Solid</Style></Border></Style></Textbox></CellContents></TablixCell>" }
function Pub($name, $note, $h, $c, $sql) {
  $head = Cell 'h0' (Esc $h[0]) ''; $row = Cell 'd0' '=Fields!label.Value' ''
  1..4 | ForEach-Object { $head += Cell "h$_" (Esc $h[$_]) ''; $row += Cell "d$_" "=Fields!v$_.Value" 'N1' }
  $rows = "<TablixRow><Height>0.25in</Height><TablixCells>$head</TablixCells></TablixRow><TablixRow><Height>0.25in</Height><TablixCells>$row</TablixCells></TablixRow>"
  $rdl = $tpl.Replace('__TITLE__', (Esc $name)).Replace('__NOTE__', (Esc $note)).Replace('__SQL__', (Esc $sql)).Replace('__C__', "$c").Replace('__ROWS__', $rows)
  $body = @{ '@odata.type' = '#Model.Report'; Name = $name; Path = '/Case Studies'; Content = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($rdl)) } | ConvertTo-Json
  try {
    $null = Invoke-RestMethod "$api/CatalogItems" -Method Post -Body $body -ContentType 'application/json' -UseDefaultCredentials
    $x = Invoke-WebRequest ('http://localhost/ReportServer?/Case%20Studies/' + [uri]::EscapeDataString($name) + '&rs:Format=CSV') -UseDefaultCredentials -UseBasicParsing
    "$name OK, csv lines: " + ([Text.Encoding]::UTF8.GetString($x.RawContentStream.ToArray()) -split "`n").Count
  } catch { "$name FAILED: " + $_.Exception.Message + ' ' + $_.ErrorDetails.Message }
}
try { $null = Invoke-RestMethod "$api/Folders" -Method Post -ContentType 'application/json' -UseDefaultCredentials -Body '{"@odata.type":"#Model.Folder","Name":"Case Studies","Path":"/"}' } catch { 'folder: ' + $_.Exception.Message }
$std = 'Country', 'GDP (US$ bn)', 'Population (m)', 'GDP per person (US$)', 'GDP growth %'
Pub '01 Top 10 Economies' 'Question: which economies are largest, and how fast are they growing?' $std 1 "SELECT TOP 10 country_name AS label, gdp_bn AS v1, pop_m AS v2, gdp_per_capita AS v3, gdp_growth_pct AS v4 FROM dw.v_country_year WHERE data_year=@y AND gdp_bn IS NOT NULL ORDER BY gdp_bn DESC"
Pub '02 Regional Comparison' 'Question: how is world output shared between regions?' ('Region', 'GDP (US$ bn)', 'Population (m)', 'GDP per person (US$)', 'Share of world GDP %') 1 "SELECT region AS label, SUM(gdp_bn) AS v1, SUM(pop_m) AS v2, SUM(gdp_bn)*1000/NULLIF(SUM(CASE WHEN gdp_bn IS NOT NULL THEN pop_m END),0) AS v3, 100*SUM(gdp_bn)/SUM(SUM(gdp_bn)) OVER() AS v4 FROM dw.v_country_year WHERE data_year=@y GROUP BY region ORDER BY v1 DESC"
Pub '03 Pakistan and Neighbours' 'Question: how does income per person in Pakistan compare with nearby countries?' $std 3 "SELECT country_name AS label, gdp_bn AS v1, pop_m AS v2, gdp_per_capita AS v3, gdp_growth_pct AS v4 FROM dw.v_country_year WHERE data_year=@y AND iso3 IN ('PAK','IND','CHN','BGD','IRN','AFG','LKA') ORDER BY gdp_per_capita DESC"
Pub '04 COVID-19 Shock' 'Question: how hard did 2020 hit the 15 largest economies, and had they recovered by 2021? (Year picker not used.)' ('Country', 'GDP 2019', 'GDP 2020', 'Change 2020 %', '2021 vs 2019 %') 3 "SELECT TOP 15 a.country_name AS label, a.gdp_bn AS v1, b.gdp_bn AS v2, 100*(b.gdp_bn/a.gdp_bn-1) AS v3, 100*(c.gdp_bn/a.gdp_bn-1) AS v4 FROM dw.v_country_year a JOIN dw.v_country_year b ON b.iso3=a.iso3 AND b.data_year=2020 JOIN dw.v_country_year c ON c.iso3=a.iso3 AND c.data_year=2021 WHERE a.data_year=2019 AND a.gdp_rank<=15 ORDER BY v3"
Pub '05 Income per Person Leaders' 'Question: which countries with at least 1 million people have the highest GDP per person?' ('Country', 'GDP per person (US$)', 'GDP (US$ bn)', 'Population (m)', 'Population growth %') 1 "SELECT TOP 10 country_name AS label, gdp_per_capita AS v1, gdp_bn AS v2, pop_m AS v3, pop_growth_pct AS v4 FROM dw.v_country_year WHERE data_year=@y AND pop_m>=1 AND gdp_per_capita IS NOT NULL ORDER BY gdp_per_capita DESC"
