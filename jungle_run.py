import pygame
import random
import sys

# Khởi tạo Pygame
pygame.init()

# Kích thước màn hình
WIDTH = 600
HEIGHT = 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Jungle Run Escape")
clock = pygame.time.Clock()

# Bảng Màu (Theme Rừng rậm)
C_JUNGLE = (34, 139, 34)    # Xanh lá rừng (Background)
C_PATH = (139, 69, 19)      # Nâu (Đường chạy)
C_PLAYER = (255, 215, 0)    # Vàng (Nhân vật của bạn)
C_LOG = (101, 67, 33)       # Khúc gỗ thấp (Phải Nhảy)
C_VINE = (0, 100, 0)        # Dây leo/Cành cây cao (Phải Trượt)
C_ROCK = (105, 105, 105)    # Tảng đá to (Phải Chuyển làn)
C_COIN = (255, 255, 0)      # Vàng (Buff điểm)
C_SHIELD = (0, 255, 255)    # Khiên bảo vệ (Buff bất tử)

# Cấu hình làn đường (3 Làn)
LANES = [100, 300, 500] 
LANE_WIDTH = 150

class Player:
    def __init__(self):
        self.lane = 1 # Bắt đầu ở làn giữa
        self.y = HEIGHT - 150
        self.state = "RUN" # Trạng thái: RUN, JUMP (Nhảy), SLIDE (Trượt/Nằm)
        self.state_timer = 0
        self.invincible = False # Trạng thái buff bất tử
        self.invincible_timer = 0

    def update(self):
        current_time = pygame.time.get_ticks()
        # Hồi phục lại trạng thái chạy bình thường sau khi nhảy/trượt (kéo dài 800ms)
        if self.state in ["JUMP", "SLIDE"] and current_time - self.state_timer > 800:
            self.state = "RUN"
        # Hết thời gian buff bất tử (kéo dài 5 giây)
        if self.invincible and current_time - self.invincible_timer > 5000:
            self.invincible = False

    def draw(self, surface):
        x = LANES[self.lane]
        color = C_SHIELD if self.invincible else C_PLAYER
        w, h = 60, 60 # Kích thước mặc định
        y_offset = 0
        
        # Mô phỏng hiệu ứng hình ảnh
        if self.state == "JUMP":
            w, h = 80, 80 # Phóng to khi nhảy lên (gần camera hơn)
        elif self.state == "SLIDE":
            w, h = 60, 30 # Xẹp xuống khi nằm/trượt
            y_offset = 30
            
        rect = pygame.Rect(0, 0, w, h)
        rect.center = (x, self.y + y_offset)
        
        pygame.draw.rect(surface, color, rect)
        if self.invincible:
            pygame.draw.rect(surface, (255, 255, 255), rect, 4) # Viền trắng rực rỡ khi có khiên

class Obstacle:
    def __init__(self):
        self.lane = random.randint(0, 2)
        self.y = -100
        self.type = random.choice(["LOW", "HIGH", "WALL"])
        
    def draw(self, surface):
        x = LANES[self.lane]
        if self.type == "LOW": # Khúc gỗ
            rect = pygame.Rect(0, 0, 100, 30)
            rect.center = (x, self.y)
            pygame.draw.rect(surface, C_LOG, rect)
        elif self.type == "HIGH": # Dây leo/Cành cây
            rect = pygame.Rect(0, 0, 120, 20)
            rect.center = (x, self.y - 40)
            pygame.draw.rect(surface, C_VINE, rect)
        elif self.type == "WALL": # Tảng đá
            rect = pygame.Rect(0, 0, 100, 100)
            rect.center = (x, self.y)
            pygame.draw.rect(surface, C_ROCK, rect)

class Item:
    def __init__(self):
        self.lane = random.randint(0, 2)
        self.y = -100
        self.type = random.choice(["COIN", "SHIELD"])
        
    def draw(self, surface):
        x = LANES[self.lane]
        if self.type == "COIN": # Vàng hình tròn
            pygame.draw.circle(surface, C_COIN, (x, int(self.y)), 15)
        elif self.type == "SHIELD": # Khiên hình thoi
            pygame.draw.polygon(surface, C_SHIELD, [(x, self.y-20), (x+20, self.y), (x, self.y+20), (x-20, self.y)])

def main():
    player = Player()
    objects = []
    items = []
    
    score = 0
    speed = 8
    spawn_timer = 0
    game_over = False
    
    font = pygame.font.SysFont(None, 48)
    small_font = pygame.font.SysFont(None, 32)
    
    while True:
        current_time = pygame.time.get_ticks()
        screen.fill(C_JUNGLE)
        
        # Vẽ 3 làn đường đất
        for x in LANES:
            pygame.draw.rect(screen, C_PATH, (x - LANE_WIDTH//2, 0, LANE_WIDTH, HEIGHT))
            pygame.draw.line(screen, (80, 40, 10), (x - LANE_WIDTH//2, 0), (x - LANE_WIDTH//2, HEIGHT), 3)
        pygame.draw.line(screen, (80, 40, 10), (LANES[2] + LANE_WIDTH//2, 0), (LANES[2] + LANE_WIDTH//2, HEIGHT), 3)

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
                        player.state = "JUMP"
                        player.state_timer = current_time
                    if event.key == pygame.K_DOWN and player.state == "RUN":
                        player.state = "SLIDE"
                        player.state_timer = current_time

        if not game_over:
            player.update()
            
            # Tăng độ khó theo thời gian
            speed = 8 + (score // 150) * 0.5
            
            # Sinh ra chướng ngại vật & vật phẩm buff
            spawn_timer += 1
            if spawn_timer > max(35, 90 - speed * 2):
                spawn_timer = 0
                if random.random() < 0.25: # 25% tỷ lệ ra Vật phẩm Buff
                    items.append(Item())
                else:
                    objects.append(Obstacle())
                    
            # Xử lý Chướng ngại vật
            for obj in objects[:]:
                obj.y += speed
                obj.draw(screen)
                
                # Logic Va chạm
                if abs(obj.y - player.y) < 50 and obj.lane == player.lane:
                    collision = False
                    if obj.type == "LOW" and player.state != "JUMP": collision = True
                    elif obj.type == "HIGH" and player.state != "SLIDE": collision = True
                    elif obj.type == "WALL": collision = True
                        
                    if collision:
                        if player.invincible:
                            objects.remove(obj) # Có khiên thì tông nát vật cản
                            score += 20
                        else:
                            game_over = True
                            
                # Ghi điểm nếu né thành công
                if obj.y > HEIGHT:
                    if obj in objects:
                        objects.remove(obj)
                        score += 10 

            # Xử lý Vật phẩm Buff
            for item in items[:]:
                item.y += speed
                item.draw(screen)
                
                if abs(item.y - player.y) < 50 and item.lane == player.lane:
                    if item.type == "COIN":
                        score += 100
                    elif item.type == "SHIELD":
                        player.invincible = True
                        player.invincible_timer = current_time
                    items.remove(item)
                    
                elif item.y > HEIGHT:
                    items.remove(item)

            player.draw(screen)
            
            # Giao diện Điểm số
            score_text = font.render(f"Score: {int(score)}", True, (255, 255, 255))
            screen.blit(score_text, (20, 20))
            
            if player.invincible:
                inv_text = small_font.render("SHIELD ACTIVE! Mashing through!", True, C_SHIELD)
                screen.blit(inv_text, (20, 70))

        else:
            # Giao diện Game Over
            go_text = font.render("GAME OVER", True, (255, 50, 50))
            restart_text = small_font.render("Nhan ENTER de choi lai", True, (255, 255, 255))
            screen.blit(go_text, (WIDTH//2 - 100, HEIGHT//2 - 50))
            screen.blit(restart_text, (WIDTH//2 - 130, HEIGHT//2 + 10))

        pygame.display.flip()
        clock.tick(60)

if __name__ == "__main__":
    main()