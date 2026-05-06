import tkinter as tk
from tkinter import messagebox, simpledialog
import random
import sys

class Minesweeper:
    """Windows 7 风格扫雷游戏"""
    
    # 难度预设 (行, 列, 雷数)
    DIFFICULTY = {
        "初级": (9, 9, 10),
        "中级": (16, 16, 40),
        "高级": (16, 30, 99)
    }
    
    # 数字颜色 (Windows 7 经典配色)
    COLORS = {
        1: "#0100FE",  # 蓝
        2: "#017F01",  # 绿
        3: "#FE0000",  # 红
        4: "#010080",  # 深蓝
        5: "#800000",  # 暗红
        6: "#008080",  # 青
        7: "#000000",  # 黑
        8: "#808080"   # 灰
    }
    
    def __init__(self, master):
        self.master = master
        self.master.title("扫雷")
        self.master.resizable(False, False)
        self.master.configure(bg="#c0c0c0")
        
        # 游戏状态变量
        self.rows = 9
        self.cols = 9
        self.mines = 10
        self.board = []          # -1:雷, 0-8:数字
        self.revealed = []       # 是否已揭开
        self.flags = []          # 标记状态: 0无, 1旗, 2问号
        self.cells = []          # Label 组件矩阵
        self.game_over = False
        self.game_won = False
        self.first_click = True
        self.timer_running = False
        self.timer_seconds = 0
        self.remaining_mines = self.mines
        
        # 创建菜单
        self.create_menu()
        
        # 顶部面板
        self.create_top_panel()
        
        # 游戏区域框架
        self.game_frame = tk.Frame(self.master, bg="#c0c0c0")
        self.game_frame.pack(padx=10, pady=(0, 10))
        
        # 初始化游戏板
        self.new_game(self.rows, self.cols, self.mines)
        
        # 屏蔽全局右键菜单
        self.master.bind("<Button-3>", lambda e: "break")
    
    def create_menu(self):
        """创建菜单栏"""
        menubar = tk.Menu(self.master)
        self.master.config(menu=menubar)
        
        # 游戏菜单
        game_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="游戏", menu=game_menu)
        game_menu.add_command(label="新游戏", command=self.reset_game, accelerator="F2")
        game_menu.add_separator()
        game_menu.add_command(label="初级", command=lambda: self.set_difficulty("初级"))
        game_menu.add_command(label="中级", command=lambda: self.set_difficulty("中级"))
        game_menu.add_command(label="高级", command=lambda: self.set_difficulty("高级"))
        game_menu.add_command(label="自定义...", command=self.custom_difficulty)
        game_menu.add_separator()
        game_menu.add_command(label="退出", command=self.master.quit)
        
        # 帮助菜单
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="帮助", menu=help_menu)
        help_menu.add_command(label="关于扫雷", command=self.show_about)
        
        # 快捷键 F2 新游戏
        self.master.bind("<F2>", lambda e: self.reset_game())
    
    def create_top_panel(self):
        """创建顶部信息面板（雷数、笑脸、计时器）"""
        top_frame = tk.Frame(self.master, bg="#c0c0c0", relief=tk.SUNKEN, bd=2)
        top_frame.pack(pady=10, padx=10, fill=tk.X)
        
        # 剩余雷数显示 (三位数)
        self.mines_label = tk.Label(
            top_frame, text=str(self.mines).zfill(3),
            font=("Consolas", 14, "bold"), bg="black", fg="red",
            width=3, relief=tk.SUNKEN, bd=2
        )
        self.mines_label.pack(side=tk.LEFT, padx=10, pady=5)
        
        # 笑脸按钮 (重置)
        self.smile_btn = tk.Button(
            top_frame, text="😊", font=("Segoe UI", 14),
            width=2, height=1, relief=tk.RAISED, bd=2,
            command=self.reset_game
        )
        self.smile_btn.pack(side=tk.LEFT, expand=True)
        
        # 计时器 (三位数)
        self.timer_label = tk.Label(
            top_frame, text="000",
            font=("Consolas", 14, "bold"), bg="black", fg="red",
            width=3, relief=tk.SUNKEN, bd=2
        )
        self.timer_label.pack(side=tk.RIGHT, padx=10, pady=5)
    
    def set_difficulty(self, level):
        """设置预设难度"""
        rows, cols, mines = self.DIFFICULTY[level]
        self.new_game(rows, cols, mines)
    
    def custom_difficulty(self):
        """自定义难度对话框"""
        rows = simpledialog.askinteger("自定义", "行数 (9-24):", minvalue=9, maxvalue=24)
        if rows is None: return
        cols = simpledialog.askinteger("自定义", "列数 (9-30):", minvalue=9, maxvalue=30)
        if cols is None: return
        max_mines = (rows * cols) - 1
        mines = simpledialog.askinteger("自定义", f"雷数 (10-{max_mines}):", minvalue=10, maxvalue=max_mines)
        if mines is None: return
        self.new_game(rows, cols, mines)
    
    def new_game(self, rows, cols, mines):
        """重置游戏"""
        self.rows = rows
        self.cols = cols
        self.mines = mines
        self.remaining_mines = mines
        self.board = [[0]*cols for _ in range(rows)]
        self.revealed = [[False]*cols for _ in range(rows)]
        self.flags = [[0]*cols for _ in range(rows)]  # 0:无 1:旗 2:问号
        self.first_click = True
        self.game_over = False
        self.game_won = False
        self.stop_timer()
        self.timer_seconds = 0
        self.update_timer_display()
        self.update_mines_display()
        self.smile_btn.config(text="😊")
        
        # 清除旧网格
        for widget in self.game_frame.winfo_children():
            widget.destroy()
        self.cells = []
        
        # 创建新网格
        self.create_grid()
        
        # 刷新布局，确保尺寸计算正确
        self.game_frame.update_idletasks()
        
        # 调整窗口大小（修正方法名）
        w = self.game_frame.winfo_reqwidth() + 40
        h = self.game_frame.winfo_reqheight() + 100
        self.master.geometry(f"{w}x{h}")
    
    def create_grid(self):
        """创建游戏网格 (Label组件模拟单元格)"""
        for r in range(self.rows):
            row_cells = []
            for c in range(self.cols):
                cell = tk.Label(
                    self.game_frame,
                    text="",
                    font=("Segoe UI", 10, "bold"),
                    width=2, height=1,
                    relief=tk.RAISED, bd=2,
                    bg="#c0c0c0",
                    fg="black"
                )
                cell.grid(row=r, column=c, padx=0, pady=0)
                # 绑定左右键事件
                cell.bind("<Button-1>", lambda e, r=r, c=c: self.left_click(r, c))
                cell.bind("<Button-3>", lambda e, r=r, c=c: self.right_click(r, c))
                # 禁止右键弹出菜单
                cell.bind("<Button-2>", lambda e: "break")
                cell.bind("<Button-3>", lambda e: "break")
                row_cells.append(cell)
            self.cells.append(row_cells)
    
    def place_mines(self, first_r, first_c):
        """首次点击后布置地雷，确保首次点击位置不是雷"""
        positions = [(r, c) for r in range(self.rows) for c in range(self.cols)]
        positions.remove((first_r, first_c))
        mine_positions = random.sample(positions, self.mines)
        for r, c in mine_positions:
            self.board[r][c] = -1
        
        # 计算数字
        for r in range(self.rows):
            for c in range(self.cols):
                if self.board[r][c] == -1:
                    continue
                count = 0
                for dr in [-1, 0, 1]:
                    for dc in [-1, 0, 1]:
                        nr, nc = r+dr, c+dc
                        if 0 <= nr < self.rows and 0 <= nc < self.cols:
                            if self.board[nr][nc] == -1:
                                count += 1
                self.board[r][c] = count
    
    def left_click(self, r, c):
        """左键点击处理"""
        if self.game_over or self.game_won:
            return
        if self.revealed[r][c]:
            return
        if self.flags[r][c] != 0:  # 有标记时不响应左键
            return
        
        if self.first_click:
            self.place_mines(r, c)
            self.first_click = False
            self.start_timer()
        
        self.reveal_cell(r, c)
        
        if not self.game_over and not self.game_won:
            self.check_win()
    
    def right_click(self, r, c):
        """右键点击：循环 无标记 -> 旗 -> 问号 -> 无标记"""
        if self.game_over or self.game_won:
            return
        if self.revealed[r][c]:
            return
        
        if self.first_click:
            return  # 首次点击前不能标记
        
        # 循环标记
        current = self.flags[r][c]
        if current == 0:
            self.flags[r][c] = 1
            self.cells[r][c].config(text="⚑", fg="red")
            self.remaining_mines -= 1
        elif current == 1:
            self.flags[r][c] = 2
            self.cells[r][c].config(text="?", fg="black")
            self.remaining_mines += 1
        else:  # 2 -> 0
            self.flags[r][c] = 0
            self.cells[r][c].config(text="")
        
        self.update_mines_display()
        return "break"  # 阻止右键默认行为
    
    def reveal_cell(self, r, c):
        """揭开单元格 (递归展开空白区域)"""
        if self.revealed[r][c]:
            return
        if self.flags[r][c] != 0:
            return
        
        self.revealed[r][c] = True
        cell_value = self.board[r][c]
        cell_label = self.cells[r][c]
        
        # 更新外观
        cell_label.config(relief=tk.SUNKEN, bg="#d0d0d0")
        
        if cell_value == -1:  # 踩雷
            cell_label.config(text="💣", fg="black", bg="red")
            self.game_over = True
            self.stop_timer()
            self.smile_btn.config(text="😵")
            self.reveal_all_mines()
            messagebox.showinfo("游戏结束", "很遗憾，你踩到雷了！")
            return
        
        # 显示数字或空白
        if cell_value == 0:
            cell_label.config(text="")
            # 递归展开周围
            for dr in [-1, 0, 1]:
                for dc in [-1, 0, 1]:
                    nr, nc = r+dr, c+dc
                    if 0 <= nr < self.rows and 0 <= nc < self.cols:
                        if not self.revealed[nr][nc] and self.flags[nr][nc] == 0:
                            self.reveal_cell(nr, nc)
        else:
            cell_label.config(text=str(cell_value), fg=self.COLORS.get(cell_value, "black"))
    
    def reveal_all_mines(self):
        """游戏结束时显示所有地雷"""
        for r in range(self.rows):
            for c in range(self.cols):
                if self.board[r][c] == -1:
                    if self.flags[r][c] == 1:
                        self.cells[r][c].config(text="⚑", fg="green", bg="#c0c0c0")
                    else:
                        self.cells[r][c].config(text="💣", fg="black", bg="#c0c0c0")
                elif self.flags[r][c] == 1:  # 错误标记的旗子
                    self.cells[r][c].config(text="❌", fg="red", bg="#c0c0c0")
    
    def check_win(self):
        """检查是否胜利 (所有非雷格均已揭开)"""
        for r in range(self.rows):
            for c in range(self.cols):
                if self.board[r][c] != -1 and not self.revealed[r][c]:
                    return False
        self.game_won = True
        self.stop_timer()
        self.smile_btn.config(text="😎")
        # 标记剩余地雷为旗子
        for r in range(self.rows):
            for c in range(self.cols):
                if self.board[r][c] == -1 and self.flags[r][c] != 1:
                    self.flags[r][c] = 1
                    self.cells[r][c].config(text="⚑", fg="red")
        self.remaining_mines = 0
        self.update_mines_display()
        messagebox.showinfo("恭喜！", f"你赢了！\n用时：{self.timer_seconds} 秒")
        return True
    
    def reset_game(self):
        """重置当前难度的游戏"""
        self.new_game(self.rows, self.cols, self.mines)
    
    def start_timer(self):
        """开始计时"""
        if not self.timer_running:
            self.timer_running = True
            self.update_timer()
    
    def stop_timer(self):
        """停止计时"""
        self.timer_running = False
    
    def update_timer(self):
        """每秒更新计时器显示"""
        if self.timer_running:
            self.timer_seconds += 1
            self.update_timer_display()
            self.master.after(1000, self.update_timer)
    
    def update_timer_display(self):
        """刷新计时器数字 (最大999)"""
        seconds = min(self.timer_seconds, 999)
        self.timer_label.config(text=str(seconds).zfill(3))
    
    def update_mines_display(self):
        """刷新剩余雷数 (可为负数)"""
        display = max(-99, min(self.remaining_mines, 999))
        if display < 0:
            text = f"-{abs(display):02d}"
        else:
            text = str(display).zfill(3)
        self.mines_label.config(text=text)
    
    def show_about(self):
        """关于对话框"""
        messagebox.showinfo(
            "关于扫雷",
            "Windows 7 风格扫雷\n基于 Python Tkinter\n\n"
            "左键：揭开格子\n右键：标记旗子/问号\n"
            "F2：新游戏"
        )

def main():
    root = tk.Tk()
    app = Minesweeper(root)
    root.mainloop()

if __name__ == "__main__":
    main()
