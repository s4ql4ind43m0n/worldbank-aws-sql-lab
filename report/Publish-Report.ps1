# Builds a paginated report on WorldBankDW and publishes it to Power BI Report Server.
function Cell($n, $v, $fmt) {
  "<TablixCell><CellContents><Textbox Name='$n'><Paragraphs><Paragraph><TextRuns><TextRun>" +
  "<Value>$v</Value><Style><Format>$fmt</Format></Style></TextRun></TextRuns></Paragraph></Paragraphs>" +
  "<Style><Border><Style>Solid</Style></Border></Style></Textbox></CellContents></TablixCell>" }
$head = (Cell h1 'Year') + (Cell h2 'GDP (US$ bn)') + (Cell h3 'Population (million)')
$row = (Cell d1 '=Fields!data_year.Value') + (Cell d2 '=Fields!gdp.Value' 'N1') + (Cell d3 '=Fields!pop.Value' 'N2')
$start = @'
<Report xmlns="http://schemas.microsoft.com/sqlserver/reporting/2010/01/reportdefinition">
<DataSources><DataSource Name="DW"><ConnectionProperties><DataProvider>SQL</DataProvider>
<ConnectString>Data Source=localhost;Initial Catalog=WorldBankDW</ConnectString>
<IntegratedSecurity>true</IntegratedSecurity></ConnectionProperties></DataSource></DataSources>
<DataSets><DataSet Name="Countries"><Query><DataSourceName>DW</DataSourceName>
<CommandText>SELECT iso3, country_name FROM dw.dim_country ORDER BY country_name</CommandText></Query>
<Fields><Field Name="iso3"><DataField>iso3</DataField></Field>
<Field Name="country_name"><DataField>country_name</DataField></Field></Fields></DataSet>
<DataSet Name="Facts"><Query><DataSourceName>DW</DataSourceName>
<QueryParameters><QueryParameter Name="@c"><Value>=Parameters!Country.Value</Value></QueryParameter></QueryParameters>
<CommandText>SELECT data_year, MAX(CASE WHEN unit='US$ bn' THEN value_scaled END) AS gdp,
MAX(CASE WHEN unit='million people' THEN value_scaled END) AS pop
FROM dw.fact_indicator WHERE iso3=@c GROUP BY data_year ORDER BY data_year</CommandText></Query>
<Fields><Field Name="data_year"><DataField>data_year</DataField></Field>
<Field Name="gdp"><DataField>gdp</DataField></Field>
<Field Name="pop"><DataField>pop</DataField></Field></Fields></DataSet></DataSets>
<ReportParameters><ReportParameter Name="Country"><DataType>String</DataType>
<DefaultValue><Values><Value>PAK</Value></Values></DefaultValue><Prompt>Country</Prompt>
<ValidValues><DataSetReference><DataSetName>Countries</DataSetName>
<ValueField>iso3</ValueField><LabelField>country_name</LabelField></DataSetReference></ValidValues>
</ReportParameter></ReportParameters>
<ReportSections><ReportSection><Body><ReportItems>
<Textbox Name="title"><Paragraphs><Paragraph><TextRuns><TextRun>
<Value>="World Bank indicators: " &amp; Parameters!Country.Label</Value>
<Style><FontSize>16pt</FontSize><FontWeight>Bold</FontWeight></Style>
</TextRun></TextRuns></Paragraph></Paragraphs><Height>0.4in</Height><Width>6in</Width></Textbox>
<Chart Name="gdpChart">
<ChartCategoryHierarchy><ChartMembers><ChartMember>
<Group Name="y"><GroupExpressions><GroupExpression>=Fields!data_year.Value</GroupExpression></GroupExpressions></Group>
<Label>=Fields!data_year.Value</Label></ChartMember></ChartMembers></ChartCategoryHierarchy>
<ChartSeriesHierarchy><ChartMembers><ChartMember><Label>GDP (US$ bn)</Label></ChartMember></ChartMembers></ChartSeriesHierarchy>
<ChartData><ChartSeriesCollection><ChartSeries Name="gdp"><ChartDataPoints><ChartDataPoint>
<ChartDataPointValues><Y>=Sum(Fields!gdp.Value)</Y></ChartDataPointValues>
</ChartDataPoint></ChartDataPoints><Type>Column</Type></ChartSeries></ChartSeriesCollection></ChartData>
<ChartAreas><ChartArea Name="Default"><ChartCategoryAxes><ChartAxis Name="Primary" /></ChartCategoryAxes>
<ChartValueAxes><ChartAxis Name="Primary" /></ChartValueAxes></ChartArea></ChartAreas>
<DataSetName>Facts</DataSetName><Top>0.5in</Top><Height>3in</Height><Width>6in</Width>
</Chart>
<Tablix Name="facts"><TablixBody><TablixColumns>
<TablixColumn><Width>1in</Width></TablixColumn><TablixColumn><Width>2.5in</Width></TablixColumn>
<TablixColumn><Width>2.5in</Width></TablixColumn></TablixColumns><TablixRows>
'@
$end = @'
</TablixRows></TablixBody>
<TablixColumnHierarchy><TablixMembers><TablixMember /><TablixMember /><TablixMember /></TablixMembers></TablixColumnHierarchy>
<TablixRowHierarchy><TablixMembers><TablixMember><KeepWithGroup>After</KeepWithGroup></TablixMember>
<TablixMember><Group Name="Details" /></TablixMember></TablixMembers></TablixRowHierarchy>
<DataSetName>Facts</DataSetName><Top>3.7in</Top><Height>0.5in</Height><Width>6in</Width></Tablix>
</ReportItems><Height>4.3in</Height></Body><Width>6.2in</Width><Page /></ReportSection></ReportSections>
</Report>
'@
$rdl = $start + "<TablixRow><Height>0.25in</Height><TablixCells>$head</TablixCells></TablixRow>" +
  "<TablixRow><Height>0.25in</Height><TablixCells>$row</TablixCells></TablixRow>" + $end
[IO.File]::WriteAllText("$PSScriptRoot\WorldBankIndicators.rdl", $rdl)
$body = @{ '@odata.type' = '#Model.Report'; Name = 'WorldBank Indicators'; Path = '/'
  Content = [Convert]::ToBase64String([IO.File]::ReadAllBytes("$PSScriptRoot\WorldBankIndicators.rdl")) } | ConvertTo-Json
Invoke-RestMethod http://localhost/Reports/api/v2.0/CatalogItems -Method Post -Body $body -ContentType 'application/json' -UseDefaultCredentials | ForEach-Object { "published: $($_.Path)" }
$csv = (Invoke-WebRequest 'http://localhost/ReportServer?/WorldBank%20Indicators&rs:Format=CSV' -UseDefaultCredentials -UseBasicParsing).RawContentStream.ToArray()
[Text.Encoding]::UTF8.GetString($csv) -split "`n" | Select-Object -Last 8
