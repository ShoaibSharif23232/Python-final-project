import random  # Pick a random horizontal position for each asteroid.
from pathlib import Path  # Find the settings file next to this program.
import pygame  # Draw the game and read the keyboard.

# Each number is the asteroid speed for one wave, in pixels per frame.
wave_file = Path(__file__).with_name("waves.txt")
try:
    with wave_file.open(encoding="utf-8") as settings:
        speeds = [int(line) for line in settings if line.strip()]
    if not speeds or not all(1 <= speed <= 12 for speed in speeds):
        raise ValueError("Enter a speed from 1 to 12 on each line.")
except (OSError, ValueError) as error:
    print("Using default waves:", error)  # Read this in the IDLE Shell.
    speeds = [2, 3, 4, 5]

pygame.init()  # Start Pygame.
width, height = 640, 480  # Set the window size.
screen = pygame.display.set_mode((width, height))
title = "shoaibs turrent defense"
pygame.display.set_caption(title)
clock = pygame.time.Clock()  # Keep the game running at a steady speed.
font = pygame.font.Font(None, 28)  # Use Pygame's built-in font.
turret = pygame.Rect(width // 2 - 20, height - 28, 40, 20)
big_font = pygame.font.Font(None, 54)  # Use larger text on menus.
debug, running = False, True
game_screen = "menu"  # Show the title before the first game starts.

# Draw the backdrop once so the stars stay in the same place.
space = pygame.Surface((width, height))
space.fill((13, 18, 36))
for star in range(100):
    x = random.randrange(width)
    y = random.randrange(height)
    pygame.draw.circle(space, "white", (x, y), 1 + (star % 9 == 0))

# Draw a blue planet with green continents and pale clouds.
pygame.draw.circle(space, (70, 114, 180), (505, 145), 66)
pygame.draw.circle(space, (29, 71, 129), (505, 145), 62)
pygame.draw.polygon(space, (57, 123, 97), [
    (458, 119), (479, 99), (505, 106), (515, 121), (499, 132),
    (492, 149), (477, 142), (469, 127),
])
pygame.draw.polygon(space, (57, 123, 97), [
    (493, 150), (517, 157), (522, 170), (509, 196), (499, 183),
])
pygame.draw.polygon(space, (57, 123, 97), [
    (525, 113), (543, 116), (558, 135), (547, 145), (528, 139),
])
pygame.draw.ellipse(space, (133, 170, 199), (471, 113, 38, 5))
pygame.draw.ellipse(space, (133, 170, 199), (514, 159, 41, 6))

while running:  # Repeat once per frame until the window closes.
    clock.tick(60)  # Aim for 60 frames per second.
    for event in pygame.event.get():  # Handle window and key press events.
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False  # Escape quits from any screen.
            if event.key == pygame.K_RETURN and game_screen != "playing":
                # Reset the turret, objects, and counters for a new game.
                turret.centerx = width // 2
                bullets, asteroids, powerups = [], [], []  # Store active objects as Pygame rectangles.
                wave, spawned = 0, 0  # Start at the first wave with zero asteroids sent.
                lives, score = 3, 0
                spawn_timer, shot_timer = 60, 0  # Count down in frames.
                rapid_timer = 0  # Count down the remaining frames of rapid fire.
                game_screen = "playing"
            if event.key == pygame.K_d and game_screen == "playing":
                debug = not debug  # D toggles collision outlines.
                print(f"Debug: wave={wave + 1}, lives={lives}, score={score}")

    if game_screen == "playing":
        keys = pygame.key.get_pressed()
        turret.x += 6 * (keys[pygame.K_RIGHT] - keys[pygame.K_LEFT])
        turret.clamp_ip(screen.get_rect())  # Keep the turret on screen.

        rapid_timer = max(0, rapid_timer - 1)
        shot_timer = max(0, shot_timer - 1)
        if keys[pygame.K_SPACE] and shot_timer == 0:
            bullets.append(pygame.Rect(turret.centerx - 2, turret.top - 12, 4, 12))
            shot_timer = 4 if rapid_timer else 10  # Fire faster while boosted.

        wave_size = 6 + wave * 2  # Send two more asteroids each wave.
        spawn_timer -= 1
        if spawned < wave_size and spawn_timer <= 0:
            x = random.randint(0, width - 30)
            asteroids.append(pygame.Rect(x, -30, 30, 30))
            spawned += 1
            spawn_timer = max(18, 44 - wave * 5)

        for rock in asteroids:
            rock.y += speeds[wave]  # Move each asteroid downward.

        for bullet in bullets[:]:  # Loop over a copy so removal is safe.
            bullet.y -= 9
            hit = bullet.collidelist(asteroids)  # Find the first hit, or -1.
            if hit != -1:
                rock = asteroids.pop(hit)  # Save the position for a possible drop.
                bullets.remove(bullet)
                score += 10
                if score % 40 == 0:  # Every fourth hit drops a power-up.
                    kind = "+" if score % 80 == 0 else "R"
                    box = pygame.Rect(0, 0, 24, 24)
                    box.center = rock.center
                    powerups.append((box, kind))
            elif bullet.bottom < 0:
                bullets.remove(bullet)  # Drop bullets that left the screen.

        for rock in asteroids[:]:
            if rock.colliderect(turret) or rock.top >= height:
                asteroids.remove(rock)  # A hit or missed asteroid costs a life.
                lives = max(0, lives - 1)

        for box, kind in powerups[:]:  # Move each drop and check for pickup.
            box.y += 3
            if box.colliderect(turret):
                if kind == "+":
                    lives += 1
                else:
                    rapid_timer = 300  # Five seconds at 60 frames per second.
                powerups.remove((box, kind))
            elif box.top >= height:
                powerups.remove((box, kind))

        if lives > 0 and spawned == wave_size and not asteroids:
            wave += 1  # Advance once all asteroids in this wave are gone.
            spawned, spawn_timer = 0, 60

        if lives == 0:
            game_screen = "game over"
        elif wave == len(speeds):
            game_screen = "victory"

    screen.blit(space, (0, 0))  # Paint the space backdrop on every screen.
    if game_screen == "playing":
        pygame.draw.rect(screen, "deepskyblue", turret)
        pygame.draw.rect(screen, "deepskyblue", (turret.centerx - 4, turret.top - 8, 8, 8))
        for bullet in bullets:
            pygame.draw.rect(screen, "yellow", bullet)
        for rock in asteroids:
            pygame.draw.ellipse(screen, "tomato", rock)
        for box, kind in powerups:
            color = "limegreen" if kind == "+" else "gold"
            pygame.draw.rect(screen, color, box)
            symbol = font.render(kind, True, "black")
            screen.blit(symbol, symbol.get_rect(center=box.center))
        if debug:
            for box in [turret] + bullets + asteroids + [box for box, kind in powerups]:
                pygame.draw.rect(screen, "white", box, 1)  # Show collision boxes.
    
        shown_wave = min(wave + 1, len(speeds))
        message = f"Wave {shown_wave}/{len(speeds)}    Lives {lives}    Score {score}"
        if rapid_timer:
            message += f"    Rapid fire {(rapid_timer + 59) // 60}s"
        screen.blit(font.render(message, True, "white"), (12, 12))
    else:
        if game_screen == "menu":
            heading = title
            detail = "Arrow keys to move  |  Space to shoot"
            prompt = "Enter to start  |  Esc to quit"
        else:
            heading = "Game Over" if game_screen == "game over" else "You survived!"
            detail = f"Final score: {score}"
            prompt = "Enter to play again  |  Esc to quit"

        pygame.draw.rect(screen, (13, 18, 36), (70, 168, 500, 150), border_radius=12)
        # Draw the three lines of text centered inside the menu panel.
        for words, text_font, y in [(heading, big_font, 205), (detail, font, 251),
                                    (prompt, font, 284)]:
            label = text_font.render(words, True, "white")
            screen.blit(label, label.get_rect(center=(width // 2, y)))
    pygame.display.flip()  # Show the finished frame.

pygame.quit()  # Close the game and return to IDLE.
