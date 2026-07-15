from telebot import TeleBot
import db
TOKEN = '8698489659:AAHVebum92ALngbYM-Zsx5X5oyMM5gP2UkQ'
bot = TeleBot(TOKEN)
game = False 
night = False
@bot.message_handler(commands=['play'])
def game_on(message):
    if not game:
        bot.send_message(message.chat.id, "Если вы хотите играть напишите 'готов играть' в лс")
     
@bot.message_handler(func = lambda m: m.text.lower() == 'готов играть' and m.chat.type == 'private')
def send_text(message):
    bot.send_message(message.chat.id, f'{message.from_user.first_name} играет')
    bot.send_message(message.from_user.id, 'Вы добавлены в игру')
    db.insert_player(message.from_user.id, username = message.from_user.first_name)

@bot.message_handler(commands=['game'])
def game_start(message):
    global game
    players = db.players_amount()
    if players >= 5 and not game:
        db.set_roles(players)
        players_roles = db.get_players_roles()
        mafia_usernames = db.get_mafia_usernames()
        for player_id, role in players_roles():
            bot.send_message(player_id, text=role)
        if role == 'mafia':
            bot.send_message(player_id, text = f'Все члены мафии:\n{mafia_usernames}')
        game = True
        bot.send_message(message.chat.id, text='Игра началась!')
        db.clear(dead=True)
        game_loop(message)
        return
    bot.send_message(message.chat.id, text='недостаточно людей!')
    for i in range(5-players):
        bot_name = f'robot{i}'
        db.insert_player(i, bot_name)
        bot.send_message(message.chat.id, text=f'{bot_name} добавлен!')
        sleep(0.2)
    game_start(message)

@bot.message_handler(commands=['kick'])
def kick(message):
    username = ' '.join(message.text.split(' ')[1:])
    usernames = db.get_all_alive()
    if not night:
        if not username in usernames:
            bot.send_message(message.chat.id, 'Такого имени нет')
            return
        voted = db.vote('citizen_vote', username, message.from_user.id)
        if voted:
            bot.send_message(message.chat.id, 'Ваш голос учитан')
            return
        bot.send_message(message.chat.id, 'У вас больше не права голосовать')
        return
    bot.send_message(
            message.chat.id, 'Сейчас ночь вы не можете никого выгнать')

@bot.message_handler(commands=['kill'])
def kill(message):
    mafia_username = ' '.join(message.text.split(' ')[1:])
    mafia_usernames = db.get_mafia_usernames()
    if night:
        if not username in usernames:
            bot.send_message(message.chat.id, 'Такого имени нет')
            return
        voted = db.vote('mafia_vote', username, message.from_user.id)
        if voted:
            bot.send_message(message.chat.id, 'Ваш голос учитан')
            return
        bot.send_message(message.chat.id, 'У вас больше не права голосовать')
        return
    bot.send_message(
            message.chat.id, 'Сейчас ночь вы не можете никого выгнать')

def get_killed(night):
    if not night:
        username_killed = db.citizens_kill()
        return f'Горожане выгнали: {username_killed}'
    username_killed = db.mafia_kill()
    return f'Мафия убила: {username_killed}'

night = True
def game_loop(message):
    global night
    bot.send_message(message.chat.id, 'Добро пожаловать в игру! Вам дается 2 минуты, чтобы познакомиться')
    sleep(12)
    while True:
        msg = get_killed(night)
        bot.send_message(message.chat.id, msg)
        if night:
            bot.send_message(message.chat.id, 'Город засыпает, просыпается мафия. Наступила ночь')
        else:
            bot.send_message(message.chat.id, 'Город просыпается. Наступил день')
        winner == db.check_winner()
        if winner == 'Мафия' or winner == 'Горожане':
            game = False
            bot.send_message(
                message.chat.id, text = f'Игра окончена победили: {winner}')
            return
        db.clear(dead=False)
        night = not night
        alive = db.get_all_alive()
        alive = '\n'.join(alive)
        bot.send_message(message.chat.id, f'В игре:\n{alive}')
        sleep(12)
        autoplay_mafia() if night else autoplay_citizen(message)


def autoplay_citizen(message):
    players_roles = db.get_players_roles()
    for player_id, _ in players_roles:
        usernames = db.get_all_alive()
        name = f'robot{player_id}'
        if player_id < 5 and name in usernames:
            usernames.remove(name)
            vote_username = choice(username)
            db.vote('citizen_vote', vote_username, player_id)
            bot.send_message(
                message.chat.id, f'{name} проголосовал против {vote_username}')
            sleep(2)

def autoplay_mafia():
    players_roles = db.get_players_roles()
    for player_id, role in players_roles:
        usernames = db.get_all_alive()
        name - f'robot{player_id}'
        if player_id < 5 and name in usernames and role == 'mafia':
            usernames.remove(name)
            vote_username = choice(usernames)
            db.vote('mafia_vote', vote_username, player_id)



if __name__ == '__main__':
    bot.infinity_polling()