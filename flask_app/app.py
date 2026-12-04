from flask import Flask, render_template_string, request
import pymysql
import configparser

app = Flask(__name__)

# Читаем конфиг с паролем от БД
config = configparser.ConfigParser()
config.read('/etc/site-app/db.conf')
db = config['database']

def get_db_connection():
    return pymysql.connect(
        host=db['host'],
        port=int(db.get('port', 3306)),
        user=db['user'],
        password=db['password'],
        database=db['database'],
        ssl_ca=db['ca'],
        ssl_verify_cert=True,
        ssl_verify_identity=True
    )

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        # Получаем данные из формы
        last_name = request.form.get('last_name')
        first_name = request.form.get('first_name')
        middle_name = request.form.get('middle_name')
        birth_date = request.form.get('birth_date')
        
        # Сохраняем в БД
        conn = get_db_connection()
        try:
            with conn.cursor() as cursor:
                sql = "INSERT INTO submissions (last_name, first_name, middle_name, birth_date) VALUES (%s, %s, %s, %s)"
                cursor.execute(sql, (last_name, first_name, middle_name, birth_date))
            conn.commit()
        finally:
            conn.close()
        return "Данные сохранены! <a href='/'>Назад</a>"

    return render_template_string('''
        <h1>Форма обратной связи Area57</h1>
        <form method="post">
            Фамилия: <input type="text" name="last_name"><br>
            Имя: <input type="text" name="first_name"><br>
            Отчество: <input type="text" name="middle_name"><br>
            Дата рождения: <input type="date" name="birth_date"><br>
            <input type="submit" value="Отправить">
        </form>
    ''')

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000)
