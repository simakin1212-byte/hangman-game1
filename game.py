import random

class HangmanGame:
    def __init__(self, word_list, max_wrong=6):
        self.max_wrong = max_wrong
        self.word_list = word_list
        self.reset()

    def reset(self):
        self.word = random.choice(self.word_list).upper()
        self.guessed_letters = set()
        self.wrong_guesses = 0
        self.game_over = False
        self.won = False

    def guess(self, letter):
        if self.game_over:
            return False, "Игра уже окончена."
        letter = letter.upper()
        if letter in self.guessed_letters:
            return False, "Вы уже пробовали эту букву."
        self.guessed_letters.add(letter)
        if letter in self.word:
            if all(c in self.guessed_letters for c in self.word):
                self.game_over = True
                self.won = True
            return True, "Верно!"
        else:
            self.wrong_guesses += 1
            if self.wrong_guesses >= self.max_wrong:
                self.game_over = True
                self.won = False
            return False, "Неверно!"

    def get_display_word(self):
        return ' '.join(c if c in self.guessed_letters else '_' for c in self.word)

    def get_remaining_attempts(self):
        return self.max_wrong - self.wrong_guesses

    def hint(self):
        for c in self.word:
            if c not in self.guessed_letters:
                return c
        return None