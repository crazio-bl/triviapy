import html
import requests # pyright: ignore[reportMissingModuleSource]
import random

def fetch_trivia(amount=5, difficulty=None):
    url = f'https://opentdb.com/api.php?amount={amount}'
    if difficulty:
        url += f'&difficulty={difficulty}'
        
    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        
        if data.get('response_code') == 0:
            return data['results']
        else:
            print(f"Aviso: Não foi possível buscar perguntas com as configurações. Código de resposta: {data.get('response_code')}")
            return []
            
    except requests.exceptions.RequestException as e:
        print(f"Erro na requisição: {e}")
        return []

def fetch_tradutor(text):
    decoded_text = html.unescape(text)
    
    clean_text = decoded_text.replace('&', 'and').replace('%', 'percent')
    
    from urllib.parse import quote
    
    url = f'https://clients5.google.com/translate_a/t?client=dict-chrome-ex&sl=auto&tl=pt-BR&q={quote(clean_text)}'
    
    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        
        if data and data[0] and data[0][0]:
            return data[0][0]
        else:
            return decoded_text
            
    except requests.exceptions.RequestException as e:
        return decoded_text


def select_difficulty():
    difficulties = ['easy', 'medium', 'hard']
    while True:
        print("\nSelecione a dificuldade:")
        for i, diff in enumerate(difficulties):
            print(f"{i + 1}. {diff.capitalize()}")
        
        choice = input("Digite o número da dificuldade desejada: ").strip()
        
        if choice.isdigit():
            index = int(choice) - 1
            if 0 <= index < len(difficulties):
                return difficulties[index]
        
        print("Opção inválida. Por favor, digite um número de 1 a 3.")

def start_trivia_game():
    
    print(" Bem-vindo(a) ao Jogo de Trivia! ")
    
    difficulty = select_difficulty()
    
    NUM_QUESTIONS = 10 # para mudar a quantidade de questões, apenas mudar o numero do NUM_QUESTIONS
    print(f"\nBuscando {NUM_QUESTIONS} perguntas ({difficulty.capitalize()})...")
    questions = fetch_trivia(amount=NUM_QUESTIONS, difficulty=difficulty)

    if not questions:
        print("\n Não foi possível carregar as perguntas. Tente novamente mais tarde.")
        return

    score = 0
    total_questions = len(questions)

    for i, question_data in enumerate(questions):
        print(f"\n--- Questão {i + 1} de {total_questions} ---")
        
        original_question = question_data['question']
        translated_question = fetch_tradutor(original_question)
        print(f" **Pergunta:** {translated_question}")
        

        correct_answer = html.unescape(question_data['correct_answer'])
        incorrect_answers = [html.unescape(ans) for ans in question_data['incorrect_answers']]
        
        all_options = incorrect_answers + [correct_answer]
        random.shuffle(all_options)
        
        translated_options = [fetch_tradutor(opt) for opt in all_options]
        
        
        options_map = {}
        for j, opt in enumerate(translated_options):
            option_letter = chr(65 + j) 
            options_map[option_letter] = all_options[j] 
            print(f"[{option_letter}]. {opt}")

        while True:
            user_choice_letter = input("Digite a letra da sua resposta: ").upper().strip()
            if user_choice_letter in options_map:
                break
            print("Resposta inválida. Por favor, digite uma das letras disponíveis.")

        user_answer = options_map[user_choice_letter]
        
        if user_answer == correct_answer:
            print(" **Correto!**")
            score += 1
        else:
            translated_correct_answer = fetch_tradutor(correct_answer)
            print(f" **Incorreto.** A resposta correta era: {translated_correct_answer}")

    print("\n" + "="*100)
    print(" Fim do Jogo! Placar Final ")
    print(f"Sua dificuldade selecionada: **{difficulty.capitalize()}**")
    print(f"Pontuação: **{score}** de **{total_questions}**")
    print(f"Percentual de acertos: **{(score / total_questions) * 100:.2f}%**")
    print("="*100)


if __name__ == "__main__":
    start_trivia_game()
