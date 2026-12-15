 pg.KEYDOWN and e.key in (pg.K_SPACE, pg.K_RETURN)) or (e.type == pg.MOUSEBUTTONDOWN and e.button == 1)):
                    self.state = "PLAYING"
                elif e.type == pg.MOUSEBUTTONDOWN and e.button == 1 and self.state == "PLAYING":

                    picked = next((i for i, r in enumerate(self.rows) if r.collidepoint(e.pos) and i <= self.max_idx), None)
                    if picked is not None:
                        self.switch(picked)
                    elif self.burst <= 0 and self.stage.click(e.pos) and self.stage.finished:
                        self.burst, self.origin = 0.55, pg.Vector2(e.pos)
                        self.stars = [(random.uniform(0, math.tau), random.uniform(.3, 1.4), random.choice(["#ffbd40", "#ff678e", "#8df0d9"])) for _ in range(80)]

            if self.state == "PLAYING":
                if self.burst > 0:
                    self.burst = max(0.0, self.burst - dt)
                    if self.burst == 0:
                        self.finish_stage()
                elif not self.stage.finished:
                    self.stage.update(dt)
                    if self.stage.finished and self.stage.failed:
                        self.finish_stage()

            self.draw()

    def draw(self):
        """Отрисовка текущего экрана (вступление, победа или игровой процесс)."""
        if self.state == "INTRO":
            self.screen.blit(self.intro_bg, (0, 0))
            lines = [(line, self.font_big if i == 0 else self.font,
                      (255, 215, 95) if i == 0 else ((150, 235, 175) if i == len(INTRO_TEXT) - 1 else (245, 245, 250)),
                      i in (0, len(INTRO_TEXT) - 1)) for i, line in enumerate(INTRO_TEXT)]
            self.draw_panel(lines, (255, 210, 95), y_offset=40)
        elif self.state == "VICTORY":
            self.screen.blit(self.win_bg, (0, 0))
            avg = sum(g[0] for g in self.grades) / TOTAL_STAGES
            lines = [("СЕССИЯ ЗАКРЫТА! ПОЗДРАВЛЯЕМ!", self.font_big, (110, 250, 150), True),
                     (f"Средний балл за 1 семестр: {avg:.2f} из 10", self.font, (255, 225, 130), True),
                     ("Нажмите R, чтобы начать заново, или ESC для выхода", self.font, (235, 240, 245), True)]
            self.draw_panel(lines, (110, 250, 150))
        else:
            self.screen.blit(self.stage.frame, (0, 0))

            pg.draw.rect(self.screen, (25, 28, 38), self.hp_rect, border_radius=8)
            fill_h = int((self.hp_rect.height - 6) * (self.stage.hp / MAX_HP))
            if fill_h > 0:
                pg.draw.rect(self.screen, (220, 80, 80), (self.hp_rect.x + 3, self.hp_rect.bottom - 3 - fill_h, self.hp_rect.width - 6, fill_h), border_radius=6)
            self.screen.blit(self.font.render(f"{int(self.stage.hp)}%", True, (255, 255, 255)), (self.hp_rect.x - 5, self.hp_rect.y - 28))


            pg.draw.rect(self.screen, (22, 26, 36), self.book_rect, border_radius=12)
            pg.draw.rect(self.screen, (90, 110, 145), self.book_rect, 2, border_radius=12)
            self.screen.blit(self.font.render("ЗАЧЁТКА (1 СЕМЕСТР)", True, (240, 245, 255)), (self.book_rect.x + 16, self.book_rect.y + 14))
            for i, r in enumerate(self.rows):
                unlocked, g = i <= self.max_idx, self.grades[i]
                pg.draw.rect(self.screen, (55, 75, 115) if i == self.cur else (35, 42, 58), r, border_radius=8)
                pg.draw.rect(self.screen, (255, 210, 90) if i == self.cur else (80, 95, 120), r, 2, border_radius=8)
                self.screen.blit(self.font.render(f"Уровень {i + 1}", True, (240, 240, 245) if unlocked else (110, 115, 125)), (r.x + 10, r.y + 8))
                lbl = g[1] if g else ("-" if unlocked else "закрыто")
                col = ((255, 95, 95) if g[0] == 0 else (110, 245, 150)) if g else (150, 160, 175)
                txt = self.font.render(lbl, True, col)
                self.screen.blit(txt, (r.right - txt.get_width() - 10, r.y + 8))


            _, lbl = get_grade(self.stage.time, self.stage.failed)
            top = self.font.render(f"Уровень {self.cur + 1}/9 | Время: {self.stage.time:.1f}с ({lbl}) | R - рестарт | ESC - выход", True, (255, 255, 255))
            self.screen.blit(top, (self.box.centerx - top.get_width() // 2, max(10, self.box.y - 35)))
            if self.banner:
                b = self.font.render(self.banner, True, (255, 100, 100))
                self.screen.blit(b, (self.box.centerx - b.get_width() // 2, self.box.centery))
            if self.burst > 0:
                t = 1.0 - self.burst / 0.55
                for a, s, c in self.stars:
                    ray = pg.Vector2(math.cos(a), math.sin(a)) * s * self.box.height
                    pg.draw.line(self.screen, c, self.origin + ray * t * .8, self.origin + ray * t, max(1, round(7 * (1 - t))))
        pg.display.flip()

if __name__ == "__main__":
    Game().run()
from pathlib import Path
import math, random, pygame as pg


ASSETS = Path(__file__).with_name("images")
TOTAL_STAGES, CLICKS, MAX_HP = 9, 20, 100.0
HP_PER_CLICK = MAX_HP / CLICKS
GRACE_PERIOD, REGEN_SPEED, ASPECT = 1.5, 15.0, 1.5

INTRO_TEXT = [
    "ПЕРВЫЙ СЕМЕСТР НА ФИЗТЕХЕ", "",
    "Поздравляем! Ты поступил на ФИЗТЕХ, и теперь тебя ждёт испытание - первый семестр.",
    "Впереди бесконечные семинары, сложные задачи по математическому анализу,",
    "аналитической геометрии, общей и неорганической химии, а также преподаватели,",
    "готовые проверить твои знания на прочность.", "",
    "Твоя задача - кликать на преподавателей во время семинаров, постепенно",
    "приближаясь к получению заветной оценки. Чем быстрее ты справляешься",
    "с каждым испытанием, тем выше твоя итоговая оценка.", "",
    "Сможешь ли ты преодолеть все испытания и дожить до конца зачётной недели?",
    "Твоя главная цель - выжить в первом семестре МФТИ!", "",
    "Нажмите ПРОБЕЛ или кликните мышкой, чтобы начать..."
]

PIVOTS = [(.35, .55), (.44, .53), (.60, .58), (.35, .48), (.59, .49), (.39, .42), (.44, .57), (.55, .50), (.63, .50)]
GRADE_RULES = [(1.8, 10, "отл(10)"), (3.2, 9, "отл(9)"), (4.8, 8, "отл(8)"),
               (6.8, 7, "хор(7)"), (9.0, 6, "хор(6)"), (11.5, 5, "хор(5)"), (14.5, 4, "уд(4)")]


def get_grade(t: float, failed: bool) -> tuple[int, str]:
    """Переводит время прохождения уровня в 10-балльную оценку МФТИ."""
    if failed:
        return 0, "неуд(0)"
    return next(((s, lbl) for lim, s, lbl in GRADE_RULES if t <= lim), (3, "уд(3)"))

def load_img(name: str, fallback: tuple, size=(900, 600)) -> pg.Surface:
    """Загружает картинку из папки images или создает цветную заглушку."""
    for ext in ("", ".png", ".jpg"):
        if (p := ASSETS / f"{name}{ext}").is_file():
            return pg.image.load(p).convert_alpha()
    surf = pg.Surface(size, pg.SRCALPHA)
    surf.fill(fallback)
    return surf

class Lecturer:
    """Класс уровня: хранит HP преподавателя, его масштаб, таймер и слои."""
    def __init__(self, idx: int, screen_size: tuple[int, int], box: pg.Rect):
        self.box, self.pivot = box, PIVOTS[idx]
        plate = load_img(f"{idx + 1}_bg", (55, 65, 95, 255))
        self.raw_person = load_img(f"{idx + 1}_person", (220, 170, 130, 255))

        # Размытый фон на весь экран + четкий фон уровня в центре
        self.bg = pg.transform.smoothscale(pg.transform.smoothscale(plate, (18, 12)), screen_size)
        self.bg.blit(pg.transform.smoothscale(plate, box.size), box)

        self.hp, self.time, self.grace = MAX_HP, 0.0, GRACE_PERIOD
        self.finished = self.failed = False
        self.rebuild()

    def rebuild(self):
        """Увеличивает преподавателя по мере снижения его HP и пересобирает кадр."""
        scale = 1.0 + 0.2 * (MAX_HP - self.hp) / MAX_HP
        w, h = round(self.box.width * scale), round(self.box.height * scale)
        px, py = self.pivot
        pos = (self.box.x + round((self.box.width - w) * px), self.box.y + round((self.box.height - h) * py))

        self.frame = self.bg.copy()
        self.frame.set_clip(self.box)  # Обрезаем рост преподавателя границами доски
        self.sprite = pg.transform.smoothscale(self.raw_person, (w, h))
        self.frame.blit(self.sprite, pos)
        self.rect = pg.Rect(pos, (w, h))

    def update(self, dt: float):
        """Обновляет таймер и пассивно восстанавливает HP с учетом дельта-тайма dt."""
        if self.finished:
            return
        self.time += dt
        if self.grace > 0:
            self.grace = max(0.0, self.grace - dt)  # Отсчет форы на старте
        else:
            self.hp = min(MAX_HP, self.hp + REGEN_SPEED * dt)
            if self.hp >= MAX_HP:
                self.finished = self.failed = True  # Шкала заполнилась - провал уровня
            self.rebuild()

    def click(self, pos: tuple[int, int]) -> bool:
        """Проверяет клик по непрозрачному пикселю преподавателя и снимает HP."""
        x, y = pos
        if self.finished or not self.box.collidepoint(x, y) or not self.rect.collidepoint(x, y):
            return False
        if self.sprite.get_at((x - self.rect.x, y - self.rect.y)).a < 128:
            return False  # Игнорируем клики по прозрачному фону вокруг человека
        self.hp = max(0.0, self.hp - HP_PER_CLICK)
        self.rebuild()
        self.finished = (self.hp == 0)
        return True
class Game:
    """Главный класс игры: управляет окном, циклом событий, зачеткой и отрисовкой."""
    def __init__(self):
        pg.init()
        self.screen = pg.display.set_mode((0, 0), pg.FULLSCREEN)
        self.w, self.h = self.screen.get_size()
        self.clock = pg.time.Clock()
        self.font_big = pg.font.SysFont("arial", 32, bold=True)
        self.font = pg.font.SysFont("arial", 21, bold=True)


        box_h = min(int(self.h * 0.84), int((self.w - 430) / ASPECT))
        box_w = round(box_h * ASPECT)
        self.box = pg.Rect((self.w - box_w - 220) // 2 + 30, (self.h - box_h) // 2, box_w, box_h)
        self.hp_rect = pg.Rect(max(20, self.box.x - 65), self.box.y + 35, 32, box_h - 70)
        self.book_rect = pg.Rect(self.box.right + 20, self.box.y, min(280, self.w - self.box.right - 35), box_h)

        row_h = (box_h - 60) // TOTAL_STAGES
        self.rows = [pg.Rect(self.book_rect.x + 12, self.book_rect.y + 50 + i * row_h, self.book_rect.width - 24, row_h - 6) for i in range(TOTAL_STAGES)]

        self.intro_bg = pg.transform.smoothscale(load_img("intro_bg", (18, 22, 32, 255), (self.w, self.h)), (self.w, self.h))
        self.win_bg = pg.transform.smoothscale(load_img("final", (25, 45, 35, 255), (self.w, self.h)), (self.w, self.h))
        self.reset()

    def reset(self):
        """Полный сброс прогресса (вызывается на старте и при нажатии R)."""
        self.state, self.grades, self.max_idx, self.cur = "INTRO", [None] * TOTAL_STAGES, 0, 0
        self.burst, self.stars, self.banner = 0.0, [], ""
        self.stage = Lecturer(0, (self.w, self.h), self.box)

    def switch(self, idx: int):
        """Переключает на выбранный уровень без потери оценок за остальные уровни."""
        self.cur, self.burst, self.banner = idx, 0.0, ""
        self.stage = Lecturer(idx, (self.w, self.h), self.box)

    def finish_stage(self):
        """Записывает оценку в зачетку и проверяет, можно ли закрыть сессию."""
        score, lbl = get_grade(self.stage.time, self.stage.failed)
        self.grades[self.cur] = (score, lbl)
        if self.stage.failed:
            self.banner = f"Уровень {self.cur + 1}: {lbl}! Пересдайте через зачетку."
        elif self.cur + 1 < TOTAL_STAGES:
            self.max_idx = max(self.max_idx, self.cur + 1)
            self.switch(self.cur + 1)
        elif all(g and g[0] >= 3 for g in self.grades):
            self.state = "VICTORY"  # Победа только если все 9 уровней сданы без неудов
        else:
            self.banner = "Есть неуд(0)! Выберите уровень в зачетке для пересдачи."

    def draw_panel(self, lines: list[tuple[str, pg.font.Font, tuple, bool]], border_col: tuple, y_offset=0):
        """Рисует полупрозрачную скругленную плашку с текстом по центру экрана."""
        box_w, box_h = min(980, self.w - 80), len(lines) * 34 + 60
        box = pg.Rect((self.w - box_w) // 2, (self.h - box_h) // 2 + y_offset, box_w, box_h)
        panel = pg.Surface(box.size, pg.SRCALPHA)
        pg.draw.rect(panel, (14, 18, 28, 210), panel.get_rect(), border_radius=16)
        self.screen.blit(panel, box.topleft)
        pg.draw.rect(self.screen, border_col, box, 2, border_radius=16)

        for i, (text, font, col, centered) in enumerate(lines):
            surf = font.render(text, True, col)
            x = box.centerx - surf.get_width() // 2 if centered else box.x + 32
            self.screen.blit(surf, (x, box.y + 24 + i * 34))

    def run(self):
        """Основной игровой цикл: обработка событий, обновление физики по dt и отрисовка."""
        while True:
            dt = self.clock.tick(60) / 1000.0  # Дельта-тайм кадра в секундах
            for e in pg.event.get():
                if e.type == pg.QUIT or (e.type == pg.KEYDOWN and e.key == pg.K_ESCAPE):
                    pg.quit(); return
                if e.type == pg.KEYDOWN and e.key == pg.K_r:
                    self.reset()
                elif self.state == "INTRO" and ((e.type ==
