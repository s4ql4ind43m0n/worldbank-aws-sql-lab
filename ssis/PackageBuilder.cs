using System.Collections.Generic;
using Microsoft.SqlServer.Dts.Runtime;
using Microsoft.SqlServer.Dts.Pipeline.Wrapper;
using W = Microsoft.SqlServer.Dts.Runtime.Wrapper;

public static class Etl {
  static ConnectionManager Conn(Package p, string name, string db, string server, string pwd) {
    ConnectionManager c = p.Connections.Add("OLEDB"); c.Name = name;
    c.ConnectionString = "Data Source=" + server + ";Initial Catalog=" + db + ";Provider=MSOLEDBSQL19.1;User ID=etl_user;Use Encryption for Data=Mandatory;Trust Server Certificate=True;";
    c.Properties["Password"].SetValue(c, pwd); return c; }
  static IDTSComponentMetaData100 Add(MainPipe m, string cls, string name, out CManagedComponentWrapper w) {
    IDTSComponentMetaData100 c = m.ComponentMetaDataCollection.New(); c.ComponentClassID = cls;
    w = c.Instantiate(); w.ProvideComponentProperties(); c.Name = name; return c; }
  static void Use(IDTSComponentMetaData100 c, ConnectionManager cm) {
    c.RuntimeConnectionCollection[0].ConnectionManager = DtsConvert.GetExtendedInterface(cm);
    c.RuntimeConnectionCollection[0].ConnectionManagerID = cm.ID; }
  static void Refresh(CManagedComponentWrapper w) { w.AcquireConnections(null); w.ReinitializeMetaData(); w.ReleaseConnections(); }
  static void Link(MainPipe m, IDTSOutput100 o, IDTSComponentMetaData100 to) {
    m.PathCollection.New().AttachPathAndPropagateNotifications(o, to.InputCollection[0]); }
  static Dictionary<string,int> Read(IDTSComponentMetaData100 c, CManagedComponentWrapper w, params string[] names) {
    Dictionary<string,int> ids = new Dictionary<string,int>();
    IDTSInput100 i = c.InputCollection[0]; IDTSVirtualInput100 v = i.GetVirtualInput();
    foreach (IDTSVirtualInputColumn100 col in v.VirtualInputColumnCollection)
      foreach (string n in names) if (col.Name == n) { w.SetUsageType(i.ID, v, col.LineageID, DTSUsageType.UT_READONLY); ids[n] = col.LineageID; }
    return ids; }
  static IDTSComponentMetaData100 Source(MainPipe m, ConnectionManager cm, string sql) {
    CManagedComponentWrapper w; IDTSComponentMetaData100 c = Add(m, "Microsoft.OLEDBSource", "OLE DB Source", out w);
    Use(c, cm); w.SetComponentProperty("AccessMode", 2); w.SetComponentProperty("SqlCommand", sql); Refresh(w); return c; }
  static void Destination(MainPipe m, ConnectionManager cm, IDTSOutput100 from, string table) {
    CManagedComponentWrapper w; IDTSComponentMetaData100 c = Add(m, "Microsoft.OLEDBDestination", "OLE DB Destination", out w);
    Use(c, cm); w.SetComponentProperty("AccessMode", 3); w.SetComponentProperty("OpenRowset", table);
    w.SetComponentProperty("FastLoadOptions", "TABLOCK,CHECK_CONSTRAINTS");
    Link(m, from, c); Refresh(w);
    IDTSInput100 i = c.InputCollection[0]; IDTSVirtualInput100 v = i.GetVirtualInput();
    foreach (IDTSVirtualInputColumn100 col in v.VirtualInputColumnCollection)
      foreach (IDTSExternalMetadataColumn100 e in i.ExternalMetadataColumnCollection)
        if (e.Name == col.Name) { IDTSInputColumn100 ic = w.SetUsageType(i.ID, v, col.LineageID, DTSUsageType.UT_READONLY); w.MapInputColumn(i.ID, ic.ID, e.ID); } }
  static void Derive(CManagedComponentWrapper w, IDTSOutput100 o, string name, W.DataType type, int len, string expr) {
    IDTSOutputColumn100 col = w.InsertOutputColumnAt(o.ID, o.OutputColumnCollection.Count, name, "");
    col.SetDataTypeProperties(type, len, 0, 0, 0);
    col.ErrorRowDisposition = DTSRowDisposition.RD_FailComponent; col.TruncationRowDisposition = DTSRowDisposition.RD_FailComponent;
    w.SetOutputColumnProperty(o.ID, col.ID, "Expression", expr); w.SetOutputColumnProperty(o.ID, col.ID, "FriendlyExpression", expr); }

  public static string Build(string folder, string server, string pwd) {
    Package p = new Package(); p.Name = "WorldBankETL"; p.ProtectionLevel = DTSProtectionLevel.DontSaveSensitive;
    ConnectionManager src = Conn(p, "SRC_WorldBank", "WorldBank", server, pwd);
    ConnectionManager tgt = Conn(p, "TGT_WorldBankDW", "WorldBankDW", server, pwd);

    TaskHost clear = (TaskHost)p.Executables.Add("Microsoft.ExecuteSQLTask"); clear.Name = "Clear warehouse";
    clear.Properties["Connection"].SetValue(clear, tgt.ID);
    clear.Properties["SqlStatementSource"].SetValue(clear, "DELETE FROM dw.fact_indicator; DELETE FROM dw.dim_country;");

    TaskHost dim = (TaskHost)p.Executables.Add("Microsoft.Pipeline"); dim.Name = "Load dim_country";
    MainPipe m = (MainPipe)dim.InnerObject;
    Destination(m, tgt, Source(m, src, "SELECT iso3, country_name, region, income_level FROM wb.country").OutputCollection[0], "[dw].[dim_country]");

    TaskHost fact = (TaskHost)p.Executables.Add("Microsoft.Pipeline"); fact.Name = "Load fact_indicator";
    m = (MainPipe)fact.InnerObject;
    IDTSComponentMetaData100 s = Source(m, src, "SELECT iso3, CAST(indicator_code AS NVARCHAR(30)) AS indicator_code, data_year, value FROM wb.indicator_value");

    CManagedComponentWrapper w;
    IDTSComponentMetaData100 split = Add(m, "Microsoft.ConditionalSplit", "Conditional Split", out w);
    Link(m, s.OutputCollection[0], split);
    Dictionary<string,int> ids = Read(split, w, "data_year");
    IDTSOutput100 recent = null;
    foreach (IDTSOutput100 o in split.OutputCollection) if (!o.IsErrorOut) recent = o;
    recent.Name = "Recent";
    IDTSOutput100 old = w.InsertOutput(DTSInsertPlacement.IP_BEFORE, recent.ID); old.Name = "Before2010";
    old.ErrorRowDisposition = DTSRowDisposition.RD_FailComponent; old.TruncationRowDisposition = DTSRowDisposition.RD_FailComponent;
    w.SetOutputProperty(old.ID, "EvaluationOrder", 0);
    w.SetOutputProperty(old.ID, "Expression", "#" + ids["data_year"] + " < 2010");
    w.SetOutputProperty(old.ID, "FriendlyExpression", "data_year < 2010");

    CManagedComponentWrapper lw;
    IDTSComponentMetaData100 lk = Add(m, "Microsoft.Lookup", "Lookup indicator_name", out lw);
    Use(lk, src); lw.SetComponentProperty("SqlCommand", "SELECT CAST(indicator_code AS NVARCHAR(30)) AS indicator_code, indicator_name FROM wb.indicator");
    Link(m, recent, lk); Refresh(lw);
    IDTSInput100 li = lk.InputCollection[0]; IDTSVirtualInput100 lv = li.GetVirtualInput();
    foreach (IDTSVirtualInputColumn100 col in lv.VirtualInputColumnCollection) if (col.Name == "indicator_code") {
      IDTSInputColumn100 ic = lw.SetUsageType(li.ID, lv, col.LineageID, DTSUsageType.UT_READONLY);
      lw.SetInputColumnProperty(li.ID, ic.ID, "JoinToReferenceColumn", "indicator_code"); }
    IDTSOutput100 match = lk.OutputCollection[0];
    IDTSOutputColumn100 nm = lw.InsertOutputColumnAt(match.ID, 0, "indicator_name", "");
    lw.SetOutputColumnProperty(match.ID, nm.ID, "CopyFromReferenceColumn", "indicator_name");

    CManagedComponentWrapper dw;
    IDTSComponentMetaData100 der = Add(m, "Microsoft.DerivedColumn", "Derived Column", out dw);
    Link(m, match, der);
    ids = Read(der, dw, "indicator_code", "value");
    string c = "#" + ids["indicator_code"], v = "#" + ids["value"];
    IDTSOutput100 d = der.OutputCollection[0];
    Derive(dw, d, "value_scaled", W.DataType.DT_R8, 0, c + " == \"NY.GDP.MKTP.CD\" ? " + v + " / 1000000000.0 : (" + c + " == \"SP.POP.TOTL\" ? " + v + " / 1000000.0 : " + v + ")");
    Derive(dw, d, "unit", W.DataType.DT_WSTR, 20, "(DT_WSTR,20)(" + c + " == \"NY.GDP.MKTP.CD\" ? \"US$ bn\" : (" + c + " == \"SP.POP.TOTL\" ? \"million people\" : \"as reported\"))");
    Derive(dw, d, "load_date", W.DataType.DT_DBTIMESTAMP, 0, "GETDATE()");
    Destination(m, tgt, d, "[dw].[fact_indicator]");

    p.PrecedenceConstraints.Add(clear, dim); p.PrecedenceConstraints.Add(dim, fact);
    DTSExecResult check = p.Validate(p.Connections, p.Variables, null, null);
    new Application().SaveToXml(folder + "\\WorldBankETL.dtsx", p, null);
    using (Project prj = Project.CreateProject(folder + "\\WorldBankETL.ispac")) {
      prj.Name = "WorldBankETL"; prj.ProtectionLevel = DTSProtectionLevel.DontSaveSensitive;
      prj.PackageItems.Add(p, "WorldBankETL.dtsx"); prj.Save(); }
    return "validation: " + check;
  }
}
