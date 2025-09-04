from flask import Flask, render_template, request, jsonify
import oracledb
from queries import GET_TYPES_SQL, ANALYSIS_SQL_TEMPLATE

try:
    # 윈도우 환경에서 Thick 모드로 실행
    oracledb.init_oracle_client(lib_dir=r"D:\db\instantclient_19_28")
except oracledb.Error as e:
    print(f"Oracle Instant Client 초기화 오류: {e}")
    exit(1)

app = Flask(__name__)

DB_USER = "jongro"
DB_PASSWORD = "oracle"
DB_DSN = "localhost:1521/XE"

# --- 웹 페이지 라우팅 ---

@app.route("/")
def index():
    """시작 페이지: 대시보드 또는 SQL 놀이터를 선택합니다."""
    return render_template('index.html')

@app.route("/dashboard")
def dashboard():
    """메인 대시보드 페이지를 렌더링하고, 연도 목록을 전달합니다."""
    connection = None
    years = []
    try:
        connection = oracledb.connect(user=DB_USER, password=DB_PASSWORD, dsn=DB_DSN)
        cursor = connection.cursor()
        cursor.execute("SELECT DISTINCT YEAR FROM RENTALS ORDER BY YEAR DESC")
        years = [row[0] for row in cursor.fetchall()]
    except oracledb.Error as error:
        print(f"DB 오류 (연도 조회): {error}")
    finally:
        if connection:
            connection.close()
    return render_template('dashboard.html', years=years)

@app.route("/api/types/<category>")
def get_types_for_category(category):
    """선택된 대분류에 맞는 상세 업태 목록을 JSON으로 반환합니다."""
    sql = GET_TYPES_SQL.get(category)
    if not sql:
        return jsonify([])
    connection = None
    try:
        connection = oracledb.connect(user=DB_USER, password=DB_PASSWORD, dsn=DB_DSN)
        cursor = connection.cursor()
        cursor.execute(sql)
        types = [row[0] for row in cursor.fetchall()]
        return jsonify(types)
    except oracledb.Error as error:
        print(f"API 오류 (/api/types): {error}")
        return jsonify({'error': str(error)}), 500
    finally:
        if connection:
            connection.close()


# (★★★★★ 중요 ★★★★★)
# 주소를 /api/recommend -> /api/analysis 로 수정했습니다.
@app.route("/api/analysis", methods=['POST'])
def analysis_api():
    """대시보드의 모든 필터 값을 받아 상권 분석 결과를 JSON으로 반환합니다."""
    data = request.get_json()
    category = data.get('category')
    biz_type = data.get('biz_type')
    year = data.get('year')
    gender = data.get('gender')
    age_groups = data.get('age_groups', [])
    budget = data.get('budget')

    if not all([category, biz_type, year]):
        return jsonify({'error': '대분류, 상세 업태, 연도를 선택해야 합니다.'}), 400

    restaurant_from_clause = ""
    if category == 'general':
        restaurant_from_clause = "FROM RESTAURANTS_GENERAL"
    elif category == 'service':
        restaurant_from_clause = "FROM RESTAURANTS_SERVICE"
    elif category == 'all':
        restaurant_from_clause = """
        FROM (
            SELECT REGION_ID, OP_STATUS, LICENSE_DATE, CLOSURE_DATE, TYPE_NAME FROM RESTAURANTS_GENERAL
            UNION ALL
            SELECT REGION_ID, OP_STATUS, LICENSE_DATE, CLOSURE_DATE, TYPE_NAME FROM RESTAURANTS_SERVICE
        )
        """
    
    audience_where_clause = ""
    conditions = []
    if gender and gender != 'all':
        conditions.append(f"GENDER = '{gender}'")
    if age_groups:
        age_conds = [f"(AGE >= {g.split('-')[0]} AND AGE <= {g.split('-')[1]})" for g in age_groups]
        if age_conds:
            conditions.append(f"({' OR '.join(age_conds)})")
    if conditions:
        audience_where_clause = " AND " + " AND ".join(conditions)
        
    order_by_clause = "ORDER BY (POPULATION_RANK * 0.4) + (RENTAL_RANK * 0.4) + (BIZ_COUNT_RANK * 0.2) ASC"
    if budget == 'value':
        order_by_clause = "ORDER BY (RENTAL_RANK * 0.6) + (POPULATION_RANK * 0.2) + (BIZ_COUNT_RANK * 0.2) ASC"
    elif budget == 'traffic':
        order_by_clause = "ORDER BY (POPULATION_RANK * 0.6) + (RENTAL_RANK * 0.2) + (BIZ_COUNT_RANK * 0.2) ASC"
        
    final_sql = ANALYSIS_SQL_TEMPLATE.format(
        restaurant_from_clause=restaurant_from_clause,
        audience_where_clause=audience_where_clause,
        order_by_clause=order_by_clause
    )
    
    display_sql = final_sql.replace(":year", str(year)).replace(":biz_type", f"'{biz_type}'")

    connection = None
    try:
        connection = oracledb.connect(user=DB_USER, password=DB_PASSWORD, dsn=DB_DSN)
        cursor = connection.cursor()
        cursor.execute(final_sql, year=int(year), biz_type=biz_type)
        results = cursor.fetchall()
        
        recommendations = [{
            'rank': index + 1,
            'name': row[0],
            'total_restaurants': f"{row[1]:,}" if row[1] else "N/A",
            'closure_rate': f"{row[2]} %" if row[2] is not None else "N/A",
            'avg_rental': f"{int(row[3]):,}" if row[3] else "N/A",
            'target_population': f"{int(row[4]):,}" if row[4] else "N/A"
        } for index, row in enumerate(results)]
        
        return jsonify({
            'recommendations': recommendations,
            'executed_query': display_sql
        })
    except oracledb.Error as error:
        print(f"API 오류 (/api/analysis): {error}")
        return jsonify({'error': str(error), 'executed_query': display_sql}), 500
    finally:
        if connection:
            connection.close()

@app.route('/playground', methods=['GET', 'POST'])
def playground():
    sql_query = ""
    results = {"headers": [], "rows": [], "error": None}

    if request.method == 'POST':
        sql_query = request.form.get('sql_query', '')
        
        clean_sql = sql_query.strip().rstrip(';')
        
        if not clean_sql.lower().startswith('select'):
            results['error'] = "보안상의 이유로 SELECT 쿼리만 실행할 수 있습니다."
            return render_template('playground.html', sql_query=sql_query, results=results)

        connection = None
        try:
            connection = oracledb.connect(user=DB_USER, password=DB_PASSWORD, dsn=DB_DSN)
            cursor = connection.cursor()
            cursor.execute(clean_sql)
            
            if cursor.description:
                results['headers'] = [col[0] for col in cursor.description]
            results['rows'] = cursor.fetchall()

        except oracledb.Error as e:
            results['error'] = str(e)
        finally:
            if connection:
                connection.close()

    return render_template('playground.html', sql_query=sql_query, results=results)

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000, debug=True)