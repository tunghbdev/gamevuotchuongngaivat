import pygame
import random
import sys

# Khởi tạo Pygame
pygame.init()

# Kích thước màn hình
WIDTH = 600
HEIGHT = 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("City Traffic Rush")
clock = pygame.time.Clock()

# Bảng Màu (Theme Thành phố)
C_ASPHALT = (50, 50, 50)      # Màu đường nhựa (Background)
C_LANE_MARK = (220, 220, 220) # Màu vạch kẻ đường
C_SIDEWALK = (100, 100, 100)   # Màu vỉa hè
C_PLAYER = (50, 150, 255)     # Màu xe của bạn (Xanh dương)
C_ENEMY = (255, 100, 100)      # Màu xe hơi thông thường ngược chiều (Đỏ)
C_TRUCK = (150, 150, 150)      # Màu xe tải gầm cao ngược chiều (Xám)
C_COIN = (255, 215, 0)         # Vàng (Buff điểm)
C_NITRO = (0, 255, 100)        # Bình Nitro (Buff bất tử)

# Cấu hình làn đường (3 Làn)
LANES = [100, 300, 500] 
LANE_WIDTH = 150

class PlayerCar:
    def __init__(self):
        self.lane = 1 # Bắt đầu ở làn giữa
        self.y = HEIGHT - 150
        self.state = "RUN" # Trạng thái: RUN, JUMP (Nảy lên/Vượt xe thấp), SLIDE (Hạ thấp/Chui xe tải)
        self.state_timer = 0
        self.boost = False # Trạng thái buff bất tử (Nitro)
        self.boost_timer = 0
        self.size = (80, 100) # Kích thước mặc định

    def update(self):
        current_time = pygame.time.get_ticks()
        # Hồi phục lại trạng thái chạy bình thường sau khi nhảy/trượt (kéo dài 600ms)
        if self.state in ["JUMP", "SLIDE"] and current_time - self.state_timer > 600:
            self.state = "RUN"
        # Hết thời gian buff bất tử (kéo dài 4 giây)
        if self.boost and current_time - self.boost_timer > 4000:
            self.boost = False

    def draw(self, surface):
        x = LANES[self.lane]
        w, h = self.size
        y_offset = 0
        
        color = C_NITRO if self.boost else C_PLAYER
        
        # Mô phỏng hiệu ứng hình ảnh
        if self.state == "JUMP":
            w, h = 100, 120 # Xe nảy lên cao (trông to hơn)
        elif self.state == "SLIDE":
            w, h = 80, 50 # Xe xẹp xuống để chui gầm
            y_offset = 25
            
        rect = pygame.Rect(0, 0, w, h)
        rect.center = (x, self.y + y_offset)
        
        # Vẽ thân xe chính
        pygame.draw.rect(surface, color, rect, border_radius=10)
        
        # Vẽ các chi tiết xe cơ bản
        if self.state != "SLIDE":
            # Đèn pha
            pygame.draw.circle(surface, (255, 255, 255), (rect.left + 20, rect.top + 15), 5)
            pygame.draw.circle(surface, (255, 255, 255), (rect.right - 20, rect.top + 15), 5)
            # Kính chắn gió
            glass_rect = pygame.Rect(rect.left + 15, rect.top + 30, w - 30, h // 3)
            pygame.draw.rect(surface, (0, 0, 0), glass_rect, border_radius=5)
            
        if self.boost:
            # Hiệu ứng rực rỡ khi có Nitro
            pygame.draw.rect(surface, (255, 255, 255), rect, 4, border_radius=10)

class EnemyObstacle:
    def __init__(self, speed_mult):
        self.lane = random.randint(0, 2)
        self.y = -200
        # "SEDAN" (xe thấp), "TRUCK" (xe tải gầm cao)
        self.type = random.choice(["SEDAN", "TRUCK"])
        self.speed = (5 + speed_mult) * (1.2 if self.type == "SEDAN" else 0.8) # Xe hơi đi nhanh hơn xe tải
        
    def draw(self, surface):
        x = LANES[self.lane]
        if self.type == "SEDAN":
            w, h = 80, 100
            rect = pygame.Rect(0, 0, w, h)
            rect.center = (x, self.y)
            pygame.draw.rect(surface, C_ENEMY, rect, border_radius=8)
            # Kính xe
            glass_rect = pygame.Rect(rect.left + 15, rect.top + 30, w - 30, h // 3)
            pygame.draw.rect(surface, (0, 0, 0), glass_rect, border_radius=5)
            
        elif self.type == "TRUCK":
            w, h = 120, 200
            rect = pygame.Rect(0, 0, w, h)
            rect.center = (x, self.y)
            pygame.draw.rect(surface, C_TRUCK, rect, border_radius=5)
            # Thùng xe
            pygame.draw.rect(surface, (100, 100, 100), (rect.left+10, rect.top+10, w-20, h-40), border_radius=3)

class Item:
    def __init__(self, speed):
        self.lane = random.randint(0, 2)
        self.y = -100
        self.speed = speed
        self.type = random.choice(["COIN", "NITRO"])
        
    def draw(self, surface):
        x = LANES[self.lane]
        if self.type == "COIN": # Vàng hình tròn
            pygame.draw.circle(surface, C_COIN, (x, int(self.y)), 18)
            pygame.draw.circle(surface, (255, 255, 255), (x, int(self.y)), 10, 2) # Viền trắng nhỏ
        elif self.type == "NITRO": # Bình Nitro (Hình chữ nhật)
            rect = pygame.Rect(0, 0, 30, 60)
            rect.center = (x, self.y)
            pygame.draw.rect(surface, C_NITRO, rect, border_radius=5)
            pygame.draw.rect(surface, (0, 0, 0), (x - 8, self.y - 15, 16, 10)) # Nắp bình

def main():
    player = PlayerCar()
    objects = []
    items = []
    
    score = 0
    base_speed = 6
    level = 1
    next_level_score = 1000 # Mốc điểm đầu tiên để tăng tốc
    
    spawn_timer = 0
    game_over = False
    
    font = pygame.font.SysFont(None, 48)
    small_font = pygame.font.SysFont(None, 32)
    
    lane_marks = []
    for _ in range(10):
        lane_marks.append([100, random.randint(0, HEIGHT)])
        lane_marks.append([300, random.randint(0, HEIGHT)])

    while True:
        current_time = pygame.time.get_ticks()
        screen.fill(C_ASPHALT)
        
        # Vẽ nền thành phố (đường nhựa và làn đường)
        pygame.draw.rect(screen, C_SIDEWALK, (0, 0, 50, HEIGHT))
        pygame.draw.rect(screen, C_SIDEWALK, (WIDTH - 50, 0, 50, HEIGHT))
        
        # Vẽ vạch kẻ đường (di chuyển để tạo cảm giác xe đang chạy)
        actual_speed = base_speed + (level - 1) * 2.5 # Tốc độ thực tế di chuyển nền
        for mark in lane_marks:
            mark[1] += actual_speed
            if mark[1] > HEIGHT:
                mark[1] = -50
            for lx in [LANE_WIDTH + 50, LANE_WIDTH * 2 + 50]: # Vạch phân cách giữa 3 làn
                pygame.draw.rect(screen, C_LANE_MARK, (lx - 5, mark[1], 10, 50))

        # Xử lý phím bấm
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if game_over:
                    if event.key == pygame.K_RETURN:
                        main() # Chơi lại
                else:
                    if event.key == pygame.K_LEFT and player.lane > 0:
                        player.lane -= 1
                    if event.key == pygame.K_RIGHT and player.lane < 2:
                        player.lane += 1
                    if event.key == pygame.K_UP and player.state == "RUN":
                        # Mũi tên lên: Nảy lên vượt xe hơi thấp (SEDAN)
                        player.state = "JUMP"
                        player.state_timer = current_time
                    if event.key == pygame.K_DOWN and player.state == "RUN":
                        # Mũi tên xuống: Hạ thấp chui gầm xe tải cao (TRUCK)
                        player.state = "SLIDE"
                        player.state_timer = current_time

        if not game_over:
            player.update()
            
            # --- Xử lý Tăng độ khó theo mức điểm nhất định ---
            if score >= next_level_score:
                level += 1
                base_speed += 2.5 # Tăng tốc độ cơ bản mỗi khi lên cấp
                next_level_score += 1000 * level # Mốc điểm cấp tiếp theo khó hơn
                # Một chút hiệu ứng flash màn hình
                flash = pygame.Surface((WIDTH, HEIGHT))
                flash.fill((255, 255, 255))
                screen.blit(flash, (0, 0))
                pygame.display.flip()
                pygame.time.wait(100)
            
            # Sinh ra chướng ngại vật & vật phẩm buff
            spawn_timer += 1
            if spawn_timer > max(40, 110 - base_speed * 3): # Tần suất sinh ra tăng theo tốc độ
                spawn_timer = 0
                if random.random() < 0.20: # 20% tỷ lệ ra Vật phẩm Buff
                    items.append(Item(actual_speed))
                else:
                    objects.append(EnemyObstacle(base_speed))
                    
            # Xử lý Chướng ngại vật (Xe ngược chiều)
            for obj in objects[:]:
                obj.y += obj.speed
                obj.draw(screen)
                
                # Logic Va chạm mới
                if abs(obj.y - player.y) < 100 and obj.lane == player.lane:
                    collision = False
                    if obj.type == "SEDAN" and player.state != "JUMP": 
                        collision = True
                    elif obj.type == "TRUCK" and player.state != "SLIDE": 
                        collision = True
                        
                    if collision:
                        if player.boost:
                            # Có Nitro thì tông nát xe ngược chiều!
                            objects.remove(obj)
                            score += 50 # Điểm thưởng phá xe
                        else:
                            game_over = True
                            
                # Ghi điểm nếu né thành công
                if obj.y > HEIGHT:
                    if obj in objects:
                        objects.remove(obj)
                        score += 20 * level # Thưởng điểm tăng theo cấp độ

            # Xử lý Vật phẩm Buff
            for item in items[:]:
                item.y += item.speed
                item.draw(screen)
                
                if abs(item.y - player.y) < 60 and item.lane == player.lane:
                    if item.type == "COIN":
                        score += 200
                    elif item.type == "NITRO":
                        player.boost = True
                        player.boost_timer = current_time
                    items.remove(item)
                    
                elif item.y > HEIGHT:
                    items.remove(item)

            player.draw(screen)
            
            # Giao diện Điểm số và Cấp độ
            score_text = font.render(f"Score: {int(score)}", True, (255, 255, 255))
            screen.blit(score_text, (WIDTH - 250, 20))
            
            level_text = small_font.render(f"Level: {level}", True, (200, 200, 200))
            screen.blit(level_text, (WIDTH - 250, 60))
            
            if player.boost:
                inv_text = small_font.render("NITRO BOOST! RUSHING THROUGH!", True, C_NITRO)
                screen.blit(inv_text, (WIDTH//2 - 180, 20))

        else:
            # Giao diện Game Over
            go_text = font.render("GAME OVER", True, (255, 50, 50))
            restart_text = small_font.render("Nhan ENTER de bat dau lai", True, (255, 255, 255))
            final_score_text = small_font.render(f"Final Score: {int(score)} (Level {level})", True, (255, 255, 255))
            
            screen.blit(go_text, (WIDTH//2 - 100, HEIGHT//2 - 60))
            screen.blit(final_score_text, (WIDTH//2 - 150, HEIGHT//2 + 10))
            screen.blit(restart_text, (WIDTH//2 - 140, HEIGHT//2 + 50))

        pygame.display.flip()
        clock.tick(60)

if __name__ == "__main__":
    main()