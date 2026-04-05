import re
import json

class QueryTranslator:
    @staticmethod
    def translate_script(script, direction='sqlToMongo'):
        statements = [s.strip() for s in script.split(';') if s.strip()]
        results = []
        for stmt in statements:
            if direction == 'sqlToMongo':
                results.append(QueryTranslator.sql_to_mongo(stmt))
            else:
                results.append(QueryTranslator.mongo_to_sql(stmt))
        return "\n\n".join(results)

    @staticmethod
    def sql_to_mongo(sql_query):
        sql_query = sql_query.strip().rstrip(';')
        
        # DDL: CREATE TABLE
        create_match = re.search(r'CREATE\s+TABLE\s+(\w+)', sql_query, re.IGNORECASE)
        if create_match:
            coll = create_match.group(1)
            return f'db.createCollection("{coll}")'

        # AGGREGATION: GROUP BY
        agg_match = re.search(r'SELECT\s+(.+?)\s*FROM\s+(\w+)(?:\s+WHERE\s+(.+?))?\s+GROUP\s+BY\s+(.+?)(?:\s+LIMIT\s+(\d+))?$', sql_query, re.IGNORECASE | re.DOTALL)
        if agg_match:
            select_fields, coll, where, group_by, limit = agg_match.groups()
            pipeline = []
            
            if where:
                pipeline.append({"$match": QueryTranslator._parse_sql_where(where)})
            
            # Identify the aggregate function (only COUNT(*) for now as extra feature)
            count_match = re.search(r'COUNT\(\*\)\s+(?:as\s+)?(\w+)', select_fields, re.IGNORECASE)
            alias = count_match.group(1) if count_match else "count"
            
            pipeline.append({
                "$group": {
                    "_id": f"${group_by.strip()}",
                    alias: {"$sum": 1}
                }
            })
            
            if limit: pipeline.append({"$limit": int(limit)})
            
            return f"db.{coll.strip()}.aggregate({json.dumps(pipeline, indent=2)})"

        # CRUD: INSERT
        insert_match = re.search(r'INSERT\s+INTO\s+(\w+)\s*\((.+?)\)\s*VALUES\s*(.+)', sql_query, re.IGNORECASE | re.DOTALL)
        if insert_match:
            coll, fields, all_vals = insert_match.groups()
            fields_list = [f.strip() for f in fields.split(',')]
            rows = re.findall(r'\(([^)]+)\)', all_vals)
            docs = []
            for r in rows:
                vals_list = [v.strip().strip("'").strip('"') for v in r.split(',')]
                docs.append({k: QueryTranslator._detect_type(v) for k, v in zip(fields_list, vals_list)})
            if len(docs) > 1: return f"db.{coll.strip()}.insertMany({json.dumps(docs, indent=2)})"
            elif len(docs) == 1: return f"db.{coll.strip()}.insertOne({json.dumps(docs[0])})"

        # CRUD: SELECT
        select_match = re.search(r'SELECT\s*(\*|[\w,\s]+)\s*FROM\s+(\w+)(?:\s+WHERE\s+(.+?))?(?:\s+ORDER\s+BY\s+(\w+)(?:\s+(ASC|DESC))?)?(?:\s+LIMIT\s+(\d+))?$', sql_query, re.IGNORECASE | re.DOTALL)
        if select_match:
            fields, collection, where, sort_col, sort_dir, limit = select_match.groups()
            mongo = f"db.{collection.strip()}.find("
            filter_obj = QueryTranslator._parse_sql_where(where)
            mongo += json.dumps(filter_obj)
            if fields.strip() != '*':
                proj = {f.strip(): 1 for f in fields.split(',')}
                mongo += f", {json.dumps(proj)}"
            mongo += ")"
            if sort_col:
                direction = -1 if sort_dir and sort_dir.upper() == 'DESC' else 1
                mongo += f'.sort({{"{sort_col.strip()}": {direction}}})'
            if limit: mongo += f".limit({limit})"
            return mongo
            
        update_match = re.search(r'UPDATE\s+(\w+)\s+SET\s+(.+?)(?:\s+WHERE\s+(.+))?$', sql_query, re.IGNORECASE | re.DOTALL)
        if update_match:
            coll, set_clause, where = update_match.groups()
            sets = {}
            for pair in set_clause.split(','):
                if '=' in pair:
                    k, v = pair.split('=')
                    sets[k.strip()] = QueryTranslator._detect_type(v.strip().strip("'").strip('"'))
            return f"db.{coll.strip()}.updateMany({json.dumps(QueryTranslator._parse_sql_where(where))}, {{'$set': {json.dumps(sets)}}})"

        delete_match = re.search(r'DELETE\s+FROM\s+(\w+)(?:\s+WHERE\s+(.+))?$', sql_query, re.IGNORECASE | re.DOTALL)
        if delete_match:
            coll, where = delete_match.groups()
            return f"db.{coll.strip()}.deleteMany({json.dumps(QueryTranslator._parse_sql_where(where))})"

        return f"// Unsupported Query Pattern"

    @staticmethod
    def _parse_sql_where(clause):
        if not clause: return {}
        clause = re.sub(r'\s+', ' ', clause).strip()
        if ' OR ' in clause.upper():
            parts = re.split(r'\s+OR\s+', clause, flags=re.IGNORECASE)
            return {"$or": [QueryTranslator._parse_sql_where(p) for p in parts]}
        conditions = re.split(r'\s+AND\s+', clause, flags=re.IGNORECASE)
        query = {}
        op_map = {'=': None, '>': '$gt', '<': '$lt', '>=': '$gte', '<=': '$lte', '!=': '$ne'}
        for cond in conditions:
            match = re.search(r'(\w+)\s*(=|>|<|>=|<=|!=)\s*(.+)', cond)
            if match:
                k, op, v = match.groups()
                val = QueryTranslator._detect_type(v.strip().strip("'").strip('"'))
                if op == '=': query[k] = val
                else:
                    if k not in query: query[k] = {}
                    query[k][op_map[op]] = val
        return query

    @staticmethod
    def _detect_type(val):
        try:
            if '.' in val: return float(val)
            return int(val)
        except: return val

    @staticmethod
    def mongo_to_sql(mongo):
        # MONGODB AGGREGATE TO SQL
        agg_match = re.search(r'db\.(\w+)\.aggregate\(\[([\s\S]+?)\]\)', mongo)
        if agg_match:
            coll, pipe_str = agg_match.groups()
            try:
                pipeline = json.loads(f"[{pipe_str}]")
                sql = "SELECT "
                where, group_by, limit, alias = "", "", "", "count"
                for stage in pipeline:
                    if "$match" in stage: where = QueryTranslator._parse_mongo_filter(stage["$match"])
                    if "$group" in stage:
                        group_by = stage["$group"]["_id"].replace("$", "")
                        alias = [k for k in stage["$group"].keys() if k != "_id"][0]
                    if "$limit" in stage: limit = stage["$limit"]
                
                sql += f"{group_by}, COUNT(*) as {alias} FROM {coll}"
                if where: sql += f" WHERE {where}"
                if group_by: sql += f" GROUP BY {group_by}"
                if limit: sql += f" LIMIT {limit}"
                return sql + ";"
            except: pass

        find_match = re.search(r'db\.(\w+)\.find\((.*?)\)(?:\.sort\(\{(.+?)\}\))?(?:\.limit\((\d+)\))?', mongo, re.DOTALL)
        if find_match:
            coll, args, sort_str, limit = find_match.groups()
            filter_obj, proj_obj = {}, {}
            try:
                parts = re.findall(r'\{.*?\}', args, re.DOTALL)
                if len(parts) >= 1: filter_obj = json.loads(parts[0])
                if len(parts) >= 2: proj_obj = json.loads(parts[1])
            except: pass
            fields = ", ".join(proj_obj.keys()) if proj_obj else "*"
            where = QueryTranslator._parse_mongo_filter(filter_obj)
            sql = f"SELECT {fields} FROM {coll}" + (f" WHERE {where}" if where else "")
            if sort_str:
                sort_match = re.search(r'"(\w+)"\s*:\s*(-?\d)', sort_str)
                if sort_match:
                    col, dir_val = sort_match.groups()
                    sql += f" ORDER BY {col} {'DESC' if dir_val == '-1' else 'ASC'}"
            if limit: sql += f" LIMIT {limit}"
            return sql + ";"

        insert_many = re.search(r'db\.(\w+)\.insertMany\((.+)\)', mongo, re.DOTALL)
        if insert_many:
            coll, docs_str = insert_many.groups()
            docs = json.loads(docs_str)
            fields = ", ".join(docs[0].keys())
            rows = ["(" + ", ".join([json.dumps(v) for v in d.values()]) + ")" for d in docs]
            return f"INSERT INTO {coll} ({fields}) VALUES\n" + ",\n".join(rows) + ";"

        insert_one = re.search(r'db\.(\w+)\.insertOne\((.+)\)', mongo, re.DOTALL)
        if insert_one:
            coll, doc_str = insert_one.groups()
            doc = json.loads(doc_str)
            fields = ", ".join(doc.keys())
            vals = ", ".join([json.dumps(v) for v in doc.values()])
            return f"INSERT INTO {coll} ({fields}) VALUES ({vals});"

        update_match = re.search(r'db\.(\w+)\.updateMany\((.+?),\s*\{\s*\'\$set\'\s*:\s*(.+?)\s*\}\)', mongo, re.DOTALL)
        if update_match:
            coll, filter_str, set_str = update_match.groups()
            where = QueryTranslator._parse_mongo_filter(json.loads(filter_str))
            sets = ", ".join([f"{k} = {json.dumps(v)}" for k, v in json.loads(set_str).items()])
            return f"UPDATE {coll} SET {sets}" + (f" WHERE {where};" if where else ";")

        delete_match = re.search(r'db\.(\w+)\.deleteMany\((.+)\)', mongo, re.DOTALL)
        if delete_match:
            coll, filter_str = delete_match.groups()
            where = QueryTranslator._parse_mongo_filter(json.loads(filter_str))
            return f"DELETE FROM {coll}" + (f" WHERE {where};" if where else ";")

        return f"-- Unsupported MongoDB Query Pattern"

    @staticmethod
    def _parse_mongo_filter(filter_obj):
        if not filter_obj: return ""
        if "$or" in filter_obj:
            return " OR ".join([QueryTranslator._parse_mongo_filter(p) for p in filter_obj["$or"]])
        parts = []
        op_sql = {'$gt': '>', '$lt': '<', '$gte': '>=', '$lte': '<=', '$ne': '!='}
        for k, v in filter_obj.items():
            if isinstance(v, dict):
                for op, val in v.items():
                    parts.append(f"{k} {op_sql.get(op, '=')} {json.dumps(val)}")
            else:
                parts.append(f"{k} = {json.dumps(v)}")
        return " AND ".join(parts)
