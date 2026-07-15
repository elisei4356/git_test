import sqlite3
from random import shuffle
def insert_player(player_id, username):
    con = sqlite3.connect('db.db')
    cur = con.cursor()
    sql = f"insert into players(player_id, username) VALUES ('{player_id}', '{username}')"
    cur.execute(sql)
    con.commit()
    con.close()




insert_player(123123, 'test')
def players_amount():
    con = sqlite3.connect('db.db')
    cur = con.cursor()
    sql = f'SELECT * FROM players'
    cur.execute(sql)
    res = cur.fetchall()
    con.close()
    return len(res)

#print(players_amount())

def get_mafia_usernames():
    con = sqlite3.connect('db.db')
    cur = con.cursor()
    sql = f"SELECT username FROM PLAYERS where role = 'mafia' "
    cur.execute(sql)
    data = cur.fetchall()
    names = ''
    for row in data:
        name = row[0]
        names += name + '\n'
    con.close()
    return names
#print(get_mafia_usernames())

def get_players_roles():
    con = sqlite3.connect('db.db')
    cur = con.cursor()
    sql = f'SELECT player_id, role FROM PLAYERS'
    cur.execute(sql)
    data = cur.fetchall()
    con.close()
    return data
#print(get_players_roles())


def get_all_alive():
    con = sqlite3.connect('db.db')
    cur = con.cursor()
    sql = f'SELECT username FROM players where dead = 0'
    cur.execute(sql)
    data = cur.fetchall()
    data = [row[0] for row in data]
    con.close()
    return data

#print(get_all_alive())

def set_roles(players):  # функция случайного распределения ролей
    game_roles = ['citizen'] * players  # создаём список, где все игроки сначала являются мирными жителями

    mafias = int(players * 0.3)  # вычисляем количество мафии (30% от числа игроков)

    for i in range(mafias):  # проходим нужное количество раз
        game_roles[i] = 'mafia'  # заменяем первых игроков в списке на мафию

    random.shuffle(game_roles)  # случайным образом перемешиваем список ролей

    con = sqlite3.connect("db.db")  # подключаемся к базе данных
    cur = con.cursor()  # создаём курсор

    cur.execute(f"SELECT player_id FROM PLAYERS")  # получаем ID всех игроков
    player_ids_rows = cur.fetchall()  # сохраняем список ID игроков

    # одновременно перебираем список ролей и список ID игроков
    for role, row in zip(game_roles, player_ids_rows):

        # обновляем роль игрока с соответствующим ID
        sql = f"UPDATE players SET role = '{role}' WHERE player_id = {row[0]}"

        cur.execute(sql)  # выполняем запрос UPDATE

    con.commit()  # сохраняем изменения в базе данных
    con.close()  # закрываем соединение

def vote(type, username, player_id):
    con = sqlite3.connect('db.db')
    cur = con.cursor()
    cur.execute(f"SELECT username FROM players WHERE player_id = {player_id} and dead = 0 and voted = 0")
    can_vote = cur.fetchone()
    if can_vote:
        cur.execute(f"UPDATE players SET {type} = {type} + 1 WHERE username = '{username}' ")
        cur.execute(f"UPDATE players SET voted = 1 WHERE player_id = {player_id} ")
        con.commit()
        con.close()
        return True
    con.close()
    return False
#print(vote('citizen_vote', 'elisei', 2))
#print(vote('mafia_vote', 'sergey', 1))
#print(vote('citizen_vote', 'allah', 4))
#print(vote('citizen_vote', 'abdul', 5))
#print(vote('citizen_vote', 'test', 6))


def mafia_kill():
    con = sqlite3.connect('db.db')
    cur = con.cursor()
    cur.execute(f'SELECT MAX(mafia_vote) FROM players')
    max_votes = cur.fetchone()[0]
    cur.execute(
        f"SELECT COUNT(*) FROM players WHERE dead = 0 and role = 'mafia' ")
    mafia_alive = cur.fetchone()[0]
    username_killed = 'никого'
    if max_votes == mafia_alive:
        cur.execute(f'SELECT username FROM players WHERE mafia_vote = {max_votes}')
        username_killed = cur.fetchone()[0]
        cur.execute(f"UPDATE players SET dead = 1 WHERE username = '{username_killed}' ")
        con.commit()
    con.close()
    return username_killed


def citizen_kill():
    con = sqlite3.connect('db.db')
    cur = con.cursor()
    cur.execute(f'SELECT MAX(citizen_vote) FROM players')
    max_votes = cur.fetchone()[0]
    cur.execute(f'SELECT COUNT(*) FROM players WHERE citizen_vote = {max_votes}')
    max_votes_count = cur.fetchone()[0]
    username_killed = 'никого'
    if max_votes_count == 1:
        cur.execute(f'SELECT username FROM players WHERE citizen_vote = {max_votes}')
        username_killed = cur.fetchone()[0]
        cur.execute(f"UPDATE players SET dead = 1 WHERE username = '{username_killed}' ")
        con.commit()
    con.close()
    return username_killed



def check_winner():
    con = sqlite3.connect('db.db')
    cur = con.cursor()
    cur.execute("SELECT COUNT(*) FROM players WHERE role = 'mafia' and dead = 0")
    mafia_alive = cur.fetchone()[0]
    cur.execute(
        "SELECT COUNT(*) FROM players WHERE role != 'mafia' and dead = 0")
    citizens_alive = cur.fetchone()[0]
    con.commit()
    con.close()
    if mafia_alive >= citizens_alive:
        return 'Мафия'
    if mafia_alive == 0:
        return 'Горожане'



def clear(dead=False):
    con = sqlite3.connect('db.db')
    cur = con.cursor()
    sql = f"UPDATE players SET citizen_vote = 0, mafia_vote = 0, voted = 0"
    if dead:
        sql += ', dead = 0'
    cur.execute(sql)
    con.commit()
    con.close()