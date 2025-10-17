from itertools import cycle
from numpy.random import randint
from pygame import Rect, init, time, display, QUIT, KEYDOWN, K_SPACE, K_r
from pygame.event import get
from pygame.image import load
from pygame.surfarray import array3d, pixels_alpha
from pygame.transform import rotate
import pygame
import numpy as np
from pygame.mixer import Sound
from pygame import mixer

best_score = 0

class FlappyBird(object):
    init()
    fps_clock = time.Clock()
    screen_width = 288
    screen_height = 512
    screen = display.set_mode((screen_width, screen_height))
    display.set_caption('Flappy Bird')
    base_image = load('assets/sprites/base.png').convert_alpha()
    background_day_image = load('assets/sprites/background-day.png').convert()
    background_night_image = load('assets/sprites/background-night.png').convert()
    instructions_image = load('assets/sprites/message.png').convert_alpha()
    game_over_image = load('assets/sprites/gameover.png').convert_alpha()
    score_panel = load('assets/sprites/panel_score.png').convert_alpha()
    label_new = load('assets/sprites/label_new.png').convert_alpha()

    medals = {
    'gold': load('assets/sprites/medal_gold.png').convert_alpha(),
    'silver': load('assets/sprites/medal_silver.png').convert_alpha(),
    'bronze': load('assets/sprites/medal_bronze.png').convert_alpha(),
    'platinum': load('assets/sprites/medal_platinum.png').convert_alpha()
}

    pipe_images = [rotate(load('assets/sprites/pipe-green.png').convert_alpha(), 180),
                   load('assets/sprites/pipe-green.png').convert_alpha()]
    bird_images = [load('assets/sprites/yellowbird-upflap.png').convert_alpha(),
                   load('assets/sprites/yellowbird-midflap.png').convert_alpha(),
                   load('assets/sprites/yellowbird-downflap.png').convert_alpha()]

    bird_hitmask = [pixels_alpha(image).astype(bool) for image in bird_images]
    pipe_hitmask = [pixels_alpha(image).astype(bool) for image in pipe_images]

    fps = 30
    pipe_gap_size = 120
    pipe_velocity_x = -4

    min_velocity_y = -8
    max_velocity_y = 10
    downward_speed = 1
    upward_speed = -9

    bird_index_generator = cycle([0, 1, 2, 1])

    def __init__(self):
        self.iter = self.bird_index = 0
        self.score = 0
        self.current_background = self.background_day_image
        self.switched_to_night = False
        self.can_dodge = False
        self.is_dodging = False
        self.dodge_timer = 0
        self.invincible_timer = 0  
        self.pipe_vertical_speed = 1.5
        self.show_ability_message = False



        self.bird_width = self.bird_images[0].get_width()
        self.bird_height = self.bird_images[0].get_height()
        self.pipe_width = self.pipe_images[0].get_width()
        self.pipe_height = self.pipe_images[0].get_height()

        self.bird_x = int(self.screen_width / 5)
        self.bird_y = int((self.screen_height - self.bird_height) / 2)

        self.base_x = 0
        self.base_y = self.screen_height * 0.79
        self.base_shift = self.base_image.get_width() - self.current_background.get_width()

        # pipes = [self.generate_pipe(), self.generate_pipe()]
        # pipes[0]["x_upper"] = pipes[0]["x_lower"] = self.screen_width
        # pipes[1]["x_upper"] = pipes[1]["x_lower"] = self.screen_width * 1.5
        # self.pipes = pipes

        self.pipes = []
        first_pipe = self.generate_pipe()
        second_pipe = self.generate_pipe()

        first_pipe["x_upper"] = first_pipe["x_lower"] = self.screen_width
        second_pipe["x_upper"] = second_pipe["x_lower"] = self.screen_width * 1.5

        self.pipes.append(first_pipe)
        self.pipes.append(second_pipe)

        self.current_velocity_y = 0
        self.is_flapped = False

        self.number_images = {str(i): load(f'assets/numbers/{i}.png').convert_alpha() for i in range(10)}
        self.small_number_images = {str(i): load(f'assets/numbers/small_numbers/small_{i}.png').convert_alpha() for i in range(10)
}
        self.bird_dodge_images = [load('assets/sprites/bird_red_0.png').convert_alpha(),
                                  load('assets/sprites/bird_red_1.png').convert_alpha(),
                                  load('assets/sprites/bird_red_2.png').convert_alpha()]
        self.bullet_image = load('assets/sprites/bullet10.png').convert_alpha()
        self.bullets = []
        self.disappear_effect_timer = 0  

        self.flap_sound = Sound('assets/audio/wing.wav')
        self.hit_sound = Sound('assets/audio/hit.wav')
        self.point_sound = Sound('assets/audio/point.wav')
        self.fall_sound = Sound('assets/audio/die.wav')

    def spawn_bullet(self):
        bullet_y = randint(50, int(self.base_y - 50))  
        bullet_x = self.screen_width + 10
        self.bullets.append({"x": bullet_x, "y": bullet_y})


    def generate_pipe(self):
        x = self.screen_width + 10
        gap_y = randint(2, 10) * 10 + int(self.base_y / 5)

        angle = 0
        if self.score >= 50:
            angle = randint(-45, 30)

        upper_img = rotate(self.pipe_images[0], angle)
        lower_img = rotate(self.pipe_images[1], angle)

        pipe_width_rotated = upper_img.get_width()

        return {
            "x_upper": x, 
            "y_upper": gap_y - self.pipe_height, 
            "x_lower": x, 
            "y_lower": gap_y + self.pipe_gap_size, 
            "angle": angle,
            "upper_image": upper_img,
            "lower_image": lower_img,
            "upper_mask": pygame.mask.from_surface(upper_img),
            "lower_mask": pygame.mask.from_surface(lower_img),
            "width": pipe_width_rotated,
            "direction": 1
        }

    # def is_collided(self):
         
    #     if self.bird_height + self.bird_y + 1 >= self.base_y:
    #         self.hit_sound.play()
    #         return True
    #     bird_bbox = Rect(self.bird_x, self.bird_y, self.bird_width, self.bird_height)
    #     pipe_boxes = []
    #     for pipe in self.pipes:
    #         pipe_boxes.append(Rect(pipe["x_upper"], pipe["y_upper"], self.pipe_width, self.pipe_height))
    #         pipe_boxes.append(Rect(pipe["x_lower"], pipe["y_lower"], self.pipe_width, self.pipe_height))
    #     if bird_bbox.collidelist(pipe_boxes) != -1:
    #         self.hit_sound.play()
    #         return True
    #     for i in range(2):
    #         cropped_bbox = bird_bbox.clip(pipe_boxes[i])
    #         min_x1 = cropped_bbox.x - bird_bbox.x
    #         min_y1 = cropped_bbox.y - bird_bbox.y
    #         min_x2 = cropped_bbox.x - pipe_boxes[i].x
    #         min_y2 = cropped_bbox.y - pipe_boxes[i].y
    #         if np.any(self.bird_hitmask[self.bird_index][min_x1:min_x1 + cropped_bbox.width,
    #                    min_y1:min_y1 + cropped_bbox.height] * self.pipe_hitmask[i][min_x2:min_x2 + cropped_bbox.width,
    #                                                           min_y2:min_y2 + cropped_bbox.height]):
    #             return True
    #     return False
    def is_collided(self):
        bird_img = self.bird_images[self.bird_index]
        bird_mask = pygame.mask.from_surface(bird_img)
        bird_pos = (self.bird_x, self.bird_y)

        if self.invincible_timer > 0:
            return False

        if self.bird_height + self.bird_y + 1 >= self.base_y:
            if not self.try_dodge():
                return True

        for pipe in self.pipes:
        # Upper pipe
            upper_pos = (pipe["x_upper"], pipe["y_upper"])
            offset_upper = (bird_pos[0] - upper_pos[0], bird_pos[1] - upper_pos[1])
            if pipe["upper_mask"].overlap(bird_mask, offset_upper):
                if not self.try_dodge():
                    self.hit_sound.play()
                    return True

        # Lower pipe
            lower_pos = (pipe["x_lower"], pipe["y_lower"])
            offset_lower = (bird_pos[0] - lower_pos[0], bird_pos[1] - lower_pos[1])
            if pipe["lower_mask"].overlap(bird_mask, offset_lower):
                if not self.try_dodge():
                    self.hit_sound.play()
                    return True
            
        bird_rect = Rect(self.bird_x, self.bird_y, self.bird_width, self.bird_height)
        for bullet in self.bullets:
            bullet_rect = Rect(bullet["x"], bullet["y"], self.bullet_image.get_width(), self.bullet_image.get_height())
            if bird_rect.colliderect(bullet_rect):
                if not self.try_dodge():
                    self.hit_sound.play()
                    return True
        return False

    def try_dodge(self):
        if self.can_dodge and not self.is_dodging:
            if np.random.rand() < 0.5:
                self.is_dodging = True
                self.dodge_timer = 15
                self.invincible_timer = 30
                self.disappear_effect_timer = 15
                return True  
        return False 


    def next_frame(self, action):
        if self.invincible_timer > 0:
            self.invincible_timer -= 1
        
        if action == 1:  # Player flaps
            self.flap_sound.play()
            self.current_velocity_y = self.upward_speed
            self.is_flapped = True

        bird_center_x = self.bird_x + self.bird_width / 2
        for pipe in self.pipes:
            pipe_center_x = pipe["x_upper"] + self.pipe_width / 2
            if pipe_center_x < bird_center_x < pipe_center_x + 5:
                self.point_sound.play()
                self.score += 1

                if self.score >= 20:
                    self.can_dodge = True
                    self.show_ability_message = True

                if self.score >= 50 and not self.switched_to_night:
                    self.current_background = self.background_night_image
                    self.switched_to_night = True

        
        if (self.iter + 1) % 3 == 0:
            self.bird_index = next(self.bird_index_generator)
        self.iter +=1

        self.base_x = -((-self.base_x + 100) % self.base_shift)


        if self.current_velocity_y < self.max_velocity_y and not self.is_flapped:
            self.current_velocity_y += self.downward_speed
        if self.is_flapped:
            self.is_flapped = False
        if self.is_dodging:
            self.dodge_timer -= 1
            if self.dodge_timer <= 0:
                self.is_dodging = False
        self.bird_y += min(self.current_velocity_y, self.bird_y - self.current_velocity_y - self.bird_height)
        if self.bird_y < 0:
            self.bird_y = 0
  
        for pipe in self.pipes:
            pipe["x_upper"] += self.pipe_velocity_x
            pipe["x_lower"] += self.pipe_velocity_x

            if self.score >= 30:
        
                if "direction" not in pipe:
                    pipe["direction"] = 1 

                pipe["y_upper"] += self.pipe_vertical_speed * pipe["direction"]
                pipe["y_lower"] += self.pipe_vertical_speed * pipe["direction"]

        
                if pipe["y_upper"] < -self.pipe_height + 50 or pipe["y_lower"] > self.base_y - 50:
                    pipe["direction"] *= -1

        if self.score >= 10 and self.iter % 50 == 0:
            self.spawn_bullet()

        for bullet in self.bullets:
            bullet["x"] += self.pipe_velocity_x - 2  

        self.bullets = [b for b in self.bullets if b["x"] > -self.bullet_image.get_width()]
   
        if self.pipes:
            last_pipe_x = self.pipes[-1]["x_lower"]
            if last_pipe_x < self.screen_width - 100: 
                self.pipes.append(self.generate_pipe())
        if self.pipes and self.pipes[0]["x_lower"] < -self.pipes[0]["width"]:
            del self.pipes[0]
        if self.is_collided():
            self.hit_sound.play()
            self.fall_sound.play()
            self._fall_to_ground()
            return "collided"

        # Draw everything
        self.screen.blit(self.current_background, (0, 0))
        if not self.is_dodging:
            self.screen.blit(self.bird_images[self.bird_index], (self.bird_x, self.bird_y))

        if self.disappear_effect_timer > 0:
            self.screen.blit(self.bird_dodge_images[self.bird_index], (self.bird_x, self.bird_y))
            self.disappear_effect_timer -= 1   

        for pipe in self.pipes:
            angle = pipe.get("angle", 0)

            upper_img = pygame.transform.rotate(self.pipe_images[0], angle)
            lower_img = pygame.transform.rotate(self.pipe_images[1], -angle)

            upper_rect = upper_img.get_rect(center=(pipe["x_upper"] + self.pipe_width // 2,
                                                    pipe["y_upper"] + self.pipe_height // 2))
            lower_rect = lower_img.get_rect(center=(pipe["x_lower"] + self.pipe_width // 2,
                                                    pipe["y_lower"] + self.pipe_height // 2))

            self.screen.blit(pipe["upper_image"], (pipe["x_upper"], pipe["y_upper"]))
            self.screen.blit(pipe["lower_image"], (pipe["x_lower"], pipe["y_lower"]))
            #self.screen.blit(self.pipe_images[0], (pipe["x_upper"], pipe["y_upper"]))
            #self.screen.blit(self.pipe_images[1], (pipe["x_lower"], pipe["y_lower"]))

        for bullet in self.bullets:
            self.screen.blit(self.bullet_image, (bullet["x"], bullet["y"]))

        self.screen.blit(self.base_image, (self.base_x, self.base_y))
        if self.show_ability_message: 
            font = pygame.font.SysFont('OCR-A', 12)
            text = font.render("+ Dodge ability unlocked!(50% chance)", True, (0, 0, 0))
            text_rect = text.get_rect(center=(self.screen_width // 2, int(self.base_y) + 40))
            self.screen.blit(text, text_rect)
        self.draw_score(self.score)

        display.update()
        self.fps_clock.tick(self.fps)  
        return False  # Game continues

    def _fall_to_ground(self):
        self.current_velocity_y = 0
        while self.bird_y + self.bird_height < self.base_y:
            self.current_velocity_y = min(self.current_velocity_y + self.downward_speed, self.max_velocity_y)
            self.bird_y += self.current_velocity_y

            self.screen.blit(self.current_background, (0, 0))
            for pipe in self.pipes:
                angle = pipe.get("angle", 0)

                upper_img = pygame.transform.rotate(self.pipe_images[0], angle)
                lower_img = pygame.transform.rotate(self.pipe_images[1], -angle)

                upper_rect = upper_img.get_rect(center=(pipe["x_upper"] + self.pipe_width // 2,
                                                        pipe["y_upper"] + self.pipe_height // 2))
                lower_rect = lower_img.get_rect(center=(pipe["x_lower"] + self.pipe_width // 2,
                                                        pipe["y_lower"] + self.pipe_height // 2))

                self.screen.blit(pipe["upper_image"], (pipe["x_upper"], pipe["y_upper"]))
                self.screen.blit(pipe["lower_image"], (pipe["x_lower"], pipe["y_lower"]))
                #self.screen.blit(self.pipe_images[0], (pipe["x_upper"], pipe["y_upper"]))
                #self.screen.blit(self.pipe_images[1], (pipe["x_lower"], pipe["y_lower"]))
            self.screen.blit(self.base_image, (self.base_x, self.base_y))

            angle = min(max(-self.current_velocity_y * 3, -30), 60)
            rotated_bird = rotate(self.bird_images[self.bird_index], angle)
            bird_rect = rotated_bird.get_rect(center=(self.bird_x + self.bird_width // 2,
                                                  self.bird_y + self.bird_height // 2))
            self.screen.blit(rotated_bird, bird_rect.topleft)

            self.draw_score(self.score)

            display.update()
            self.fps_clock.tick(self.fps)

    def draw_small_number(self, number, center_x, y):
        number_str = str(number)
        total_width = sum(self.small_number_images[d].get_width() for d in number_str)
        x = (center_x - total_width) // 2
        for digit in number_str:
            self.screen.blit(self.small_number_images[digit], (x, y))
            x += self.small_number_images[digit].get_width() + 1

    def draw_score(self, score):
        score_str = str(score)
        total_width = sum(self.number_images[digit].get_width() for digit in score_str)
        x_offset = (self.screen_width - total_width) // 2
        for digit in score_str:
            self.screen.blit(self.number_images[digit], (x_offset, 10))
            x_offset += self.number_images[digit].get_width()

    def show_game_over_screen(self):
        global best_score

        self.screen.blit(self.current_background, (0, 0))
        self.screen.blit(self.base_image, (self.base_x, self.base_y))
        self.screen.blit(self.game_over_image, (50, 100))  # Centered Game Over image

        panel_x = (self.screen_width - self.score_panel.get_width()) // 2
        panel_y = 200
        self.screen.blit(self.score_panel, (panel_x, panel_y))

        score_center_x = panel_x + 270  
        score_y = panel_y + 18
        best_score_y = panel_y + 40 

        # Update best score
        is_new_record = False
        if self.score > best_score:
            best_score = self.score
            is_new_record = True

        self.draw_small_number(self.score, center_x=score_center_x, y=score_y)
        self.draw_small_number(best_score, center_x=score_center_x, y=best_score_y)

        if is_new_record:
            self.screen.blit(self.label_new, (90,190))

        # Draw medal
        if self.score >= 100:
            medal = self.medals['platinum']
        elif self.score >= 50:
            medal = self.medals['gold']
        elif self.score >=20:
            medal = self.medals['silver']
        elif self.score >=10:
            medal = self.medals['bronze']
        else:
            medal = None

        if medal:
            self.screen.blit(medal, (panel_x + 15, panel_y + 20))

        font = pygame.font.SysFont('OCR-A', 15)
        text = font.render("Press R to Restart", True, (0, 0, 0))
        text_rect = text.get_rect(center=(self.screen_width // 2, panel_y + 80))
        self.screen.blit(text, text_rect) 

        display.update()

        # Wait for user input to restart or quit
        waiting = True
        while waiting: 
            for event in get():
                if event.type == QUIT:
                    exit()
                if event.type == KEYDOWN and event.key == K_r:
                    waiting = False



# Main loop for manual play
if __name__ == "__main__":
    while True:
        game = FlappyBird()
        game_over = False

        mixer.init()
        mixer.music.load('assets/audio/chiptune-one.ogg')
        mixer.music.play(-1)

        # Display instructions screen
        game.screen.blit(game.current_background, (0, 0))
        game.screen.blit(game.instructions_image, (50, 150)) 
        display.update()
    

        # Wait for player to press SPACE to start
        waiting = True
        while waiting:
            for event in get():
                if event.type == QUIT:
                    exit()
                if event.type == KEYDOWN and event.key == K_SPACE:
                    waiting = False

        while not game_over:
            action = 0  # Default action: no flap
            for event in get():
                if event.type == QUIT:
                    exit()
                if event.type == KEYDOWN and event.key == K_SPACE:
                    action = 1  # Flap
            game_over = game.next_frame(action)

        # Show Game Over screen
        game.show_game_over_screen()
    