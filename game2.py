import pygame
import random
from config2 import (WINDOW_WIDTH, WINDOW_HEIGHT, SQUARE_SIZE, 
                   BLACK, RED, GREEN, WHITE, YELLOW, BLUE, DARK_GREEN, GRAY,
                   SQUARE_SPEED, START_SCORE, SCORE_INCREMENT, 
                   INITIAL_LENGTH, GRID_WIDTH, GRID_HEIGHT)

class SquareGame:
    def __init__(self):
        pygame.init()
        pygame.font.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Змейка")
        
        # Создаем шрифт для отображения счета
        self.font = pygame.font.SysFont(None, 36)
        self.big_font = pygame.font.SysFont(None, 72)
        
        # Начальная позиция головы змейки (в центре экрана)
        self.reset_game()
        
        # Игровые параметры
        self.game_over = False
        self.paused = False
        
        # Переменная для анимации "съедения"
        self.eating_animation = 0
        
        # Таймер для движения змейки
        self.move_timer = 0
        self.move_delay = 100  # Задержка между движениями (мс)

    def reset_game(self):
        """Сброс игры до начального состояния"""
        # Начальная позиция головы змейки
        start_x = GRID_WIDTH // 2
        start_y = GRID_HEIGHT // 2
        
        # Тело змейки - список сегментов [x, y] в координатах сетки
        # Первый элемент - голова
        self.snake = [[start_x, start_y]]
        
        # Добавляем начальные сегменты тела
        for i in range(1, INITIAL_LENGTH):
            self.snake.append([start_x - i, start_y])
        
        # Направление движения (по умолчанию вправо)
        self.direction = "right"
        self.next_direction = "right"  # Следующее направление для плавной смены
        
        # Создаем еду в случайном месте
        self.food_x, self.food_y = self.generate_food_position()
        
        # Счет игры
        self.score = START_SCORE

    def generate_food_position(self):
        """Генерирует позицию для еды, которая не совпадает с телом змейки"""
        while True:
            food_x = random.randint(0, GRID_WIDTH - 1)
            food_y = random.randint(0, GRID_HEIGHT - 1)
            
            # Проверяем, чтобы еда не появилась на змейке
            if [food_x, food_y] not in self.snake:
                return food_x, food_y

    def handle_input(self, event):
        """Обрабатывает нажатия клавиш"""
        if event.type == pygame.QUIT:
            return False
        
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return False
            elif event.key == pygame.K_r and self.game_over:
                self.reset_game()
                self.game_over = False
                return True
            elif event.key == pygame.K_p:
                self.paused = not self.paused
            
            if not self.paused and not self.game_over:
                # Нажатие WASD для изменения направления
                if event.key == pygame.K_w and self.direction != "down":
                    self.next_direction = "up"
                elif event.key == pygame.K_s and self.direction != "up":
                    self.next_direction = "down"
                elif event.key == pygame.K_a and self.direction != "right":
                    self.next_direction = "left"
                elif event.key == pygame.K_d and self.direction != "left":
                    self.next_direction = "right"
        
        return True

    def update_position(self):
        """Обновляет позицию змейки"""
        if self.paused or self.game_over:
            return
            
        # Обновляем направление
        self.direction = self.next_direction
        
        # Получаем текущую позицию головы
        head_x, head_y = self.snake[0]
        
        # Вычисляем новую позицию головы в зависимости от направления
        if self.direction == "up":
            new_head = [head_x, head_y - 1]
        elif self.direction == "down":
            new_head = [head_x, head_y + 1]
        elif self.direction == "left":
            new_head = [head_x - 1, head_y]
        elif self.direction == "right":
            new_head = [head_x + 1, head_y]
        
        # Проверка столкновения со стенами
        if (new_head[0] < 0 or new_head[0] >= GRID_WIDTH or 
            new_head[1] < 0 or new_head[1] >= GRID_HEIGHT):
            self.game_over = True
            return
        
        # Проверка столкновения с собой
        if new_head in self.snake:
            self.game_over = True
            return
        
        # Добавляем новую голову в начало
        self.snake.insert(0, new_head)
        
        # Проверка съедания еды
        if new_head[0] == self.food_x and new_head[1] == self.food_y:
            # Увеличиваем счет
            self.score += SCORE_INCREMENT
            
            # Создаем новую еду
            self.food_x, self.food_y = self.generate_food_position()
            
            # Запускаем анимацию "съедения"
            self.eating_animation = 10
        else:
            # Удаляем хвост только если не съели еду
            self.snake.pop()
        
        # Обновляем анимацию
        if self.eating_animation > 0:
            self.eating_animation -= 1

    def draw_grid(self):
        """Рисует сетку для змейки"""
        for x in range(0, WINDOW_WIDTH, SQUARE_SIZE):
            pygame.draw.line(self.screen, GRAY, (x, 0), (x, WINDOW_HEIGHT), 1)
        for y in range(0, WINDOW_HEIGHT, SQUARE_SIZE):
            pygame.draw.line(self.screen, GRAY, (0, y), (WINDOW_WIDTH, y), 1)

    def run(self):
        running = True
        clock = pygame.time.Clock()
        
        while running:
            # 1. Обработка событий
            for event in pygame.event.get(): 
                if not self.handle_input(event):
                    running = False
            
            # 2. Обновление позиции с таймером
            current_time = pygame.time.get_ticks()
            if current_time - self.move_timer > self.move_delay:
                self.update_position()
                self.move_timer = current_time
            
            # 3. Отрисовка
            self.screen.fill(BLACK)
            
            # Рисуем сетку
            self.draw_grid()
            
            # Отображаем счет
            score_text = self.font.render(f"Счет: {self.score}", True, YELLOW)
            score_rect = score_text.get_rect()
            score_rect.topright = (WINDOW_WIDTH - 10, 10)
            self.screen.blit(score_text, score_rect)
            
            # Отображаем длину змейки
            length_text = self.font.render(f"Длина: {len(self.snake)}", True, WHITE)
            length_rect = length_text.get_rect()
            length_rect.topleft = (10, 10)
            self.screen.blit(length_text, length_rect)
            
            # Рисуем змейку
            for i, segment in enumerate(self.snake):
                # Координаты для отрисовки (умножаем на размер клетки)
                x = segment[0] * SQUARE_SIZE
                y = segment[1] * SQUARE_SIZE
                
                # Голова - зеленый, тело - темно-зеленый
                color = GREEN if i == 0 else DARK_GREEN
                pygame.draw.rect(self.screen, color, 
                               (x, y, SQUARE_SIZE, SQUARE_SIZE))
                
                # Рисуем обводку для каждого сегмента
                pygame.draw.rect(self.screen, WHITE, 
                               (x, y, SQUARE_SIZE, SQUARE_SIZE), 1)
                
                # Рисуем глаза у головы
                if i == 0:
                    # Определяем позицию глаз в зависимости от направления
                    eye_size = SQUARE_SIZE // 5
                    if self.direction == "right":
                        eye1 = (x + SQUARE_SIZE - eye_size - 2, y + eye_size)
                        eye2 = (x + SQUARE_SIZE - eye_size - 2, y + SQUARE_SIZE - eye_size * 2)
                    elif self.direction == "left":
                        eye1 = (x + 2, y + eye_size)
                        eye2 = (x + 2, y + SQUARE_SIZE - eye_size * 2)
                    elif self.direction == "up":
                        eye1 = (x + eye_size, y + 2)
                        eye2 = (x + SQUARE_SIZE - eye_size * 2, y + 2)
                    elif self.direction == "down":
                        eye1 = (x + eye_size, y + SQUARE_SIZE - eye_size - 2)
                        eye2 = (x + SQUARE_SIZE - eye_size * 2, y + SQUARE_SIZE - eye_size - 2)
                    
                    pygame.draw.rect(self.screen, BLACK, 
                                   (eye1[0], eye1[1], eye_size, eye_size))
                    pygame.draw.rect(self.screen, BLACK, 
                                   (eye2[0], eye2[1], eye_size, eye_size))
            
            # Рисуем анимацию "съедения", если она активна
            if self.eating_animation > 0:
                glow_size = SQUARE_SIZE + self.eating_animation * 2
                glow_x = self.food_x * SQUARE_SIZE - (glow_size - SQUARE_SIZE) // 2
                glow_y = self.food_y * SQUARE_SIZE - (glow_size - SQUARE_SIZE) // 2
                pygame.draw.rect(self.screen, BLUE, 
                               (glow_x, glow_y, glow_size, glow_size), 
                               border_radius=5)
            
            # Рисуем еду (красный квадрат)
            pygame.draw.rect(self.screen, RED, 
                           (self.food_x * SQUARE_SIZE, self.food_y * SQUARE_SIZE, 
                            SQUARE_SIZE, SQUARE_SIZE), border_radius=5)
            
            # Если игра окончена, показываем сообщение
            if self.game_over:
                # Полупрозрачная панель
                overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 180))
                self.screen.blit(overlay, (0, 0))
                
                game_over_text = self.big_font.render("ИГРА ОКОНЧЕНА", True, RED)
                score_text = self.font.render(f"Финальный счет: {self.score}", True, YELLOW)
                restart_text = self.font.render("Нажмите R для перезапуска", True, WHITE)
                
                self.screen.blit(game_over_text, 
                               (WINDOW_WIDTH // 2 - game_over_text.get_width() // 2, 
                                WINDOW_HEIGHT // 2 - 80))
                self.screen.blit(score_text, 
                               (WINDOW_WIDTH // 2 - score_text.get_width() // 2, 
                                WINDOW_HEIGHT // 2))
                self.screen.blit(restart_text, 
                               (WINDOW_WIDTH // 2 - restart_text.get_width() // 2, 
                                WINDOW_HEIGHT // 2 + 50))
            
            # Если игра на паузе, показываем сообщение
            if self.paused and not self.game_over:
                pause_text = self.big_font.render("ПАУЗА", True, YELLOW)
                continue_text = self.font.render("Нажмите P для продолжения", True, WHITE)
                
                self.screen.blit(pause_text, 
                               (WINDOW_WIDTH // 2 - pause_text.get_width() // 2, 
                                WINDOW_HEIGHT // 2 - 40))
                self.screen.blit(continue_text, 
                               (WINDOW_WIDTH // 2 - continue_text.get_width() // 2, 
                                WINDOW_HEIGHT // 2 + 40))
            
            pygame.display.flip()
            
            # Ограничиваем частоту кадров для стабильности
            clock.tick(60) 
        
        pygame.quit()