let
    Raw = File.Contents(SourcePath),
    Rows = Csv.Document(Raw, [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Rows, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"joined", type number}, {"age", type number}, {"starters", type number}, {"active", type number}, {"retention", type number}, {"cohort", type text}, {"month", type text}, {"inactive", type number}}, "en-NZ")
in
    Typed