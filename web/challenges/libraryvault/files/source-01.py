@api_bp.route("/catalog")
def catalog():
    table = request.args.get("table", "books")
    sort  = request.args.get("sort",  "year")
    if not _IDENT.match(table) or not _IDENT.match(sort):
        return jsonify({"error": "invalid parameters"}), 400
    ...
    if sort not in table_columns(conn, table):
        return jsonify({"error": "invalid sort"}), 400
    ...
    result = catalog_query(conn, table, sort, ...)
