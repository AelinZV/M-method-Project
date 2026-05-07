from fract import Fract
from printSol import print_solution, print_general_solution
import copy
from typing import Optional

class Mmethod:

    def __init__(self, A, b, c, is_min=False):
        self.m = len(A)
        self.n = len(A[0])
        self.flip_z = is_min
        self.original_c = c[:]
        
        if is_min:
            c = [-cj for cj in c] #min->max
        
        c_for_table = [-cj for cj in c] #Z to -
        
        self.artificial_cols_idx = list(range(self.n, self.n + self.m))
        
        self.table = [] #заполнение ------------------------------------
        for i in range(self.m):
            row = [Fract(0) for _ in range(self.n + self.m + 1)]
            for j in range(self.n):
                row[j] = A[i][j]
            row[self.n + i] = Fract(1)
            row[-1] = b[i]
            self.table.append(row)
        
        z_row = [Fract(0) for _ in range(self.n + self.m + 1)]
        for j in range(self.n):
            z_row[j] = c_for_table[j]
        z_row[-1] = Fract(0)
        self.table.append(z_row)
        
        m_row = [Fract(0) for _ in range(self.n + self.m + 1)]
        for i in range(self.m):
            for j in range(self.n):
                m_row[j] = m_row[j] - A[i][j]
            m_row[-1] = m_row[-1] - b[i]
        self.table.append(m_row) #----------------------------------------
        
        self.basis = list(self.artificial_cols_idx)
        self.phase = 1
        self.iteration = 0
    
    def get_var_name(self, col):
        if col < self.n:
            return f"x_{col+1}"
        else:
            return f"x_{col+1}"
    
    def format_row(self, value, width=10):
        s = str(value)
        return s.center(width)
    
    def print_table(self):

        print(f"\n{'='*80}")
        print(f"Таблица {self.iteration}")
        print(f"Базис: {[self.get_var_name(v) for v in self.basis]}")
        print(f"{'='*80}")

        if self.phase == 1:
            num_cols = self.n + self.m
        else:
            num_cols = self.n

        col_width = 12
        
        headers = ["Б.п."] #шапка--------------------------------
        for j in range(num_cols):
            headers.append(self.get_var_name(j).rjust(2))
        headers.append("b")
        header_line = "".join(h.center(col_width) for h in headers)
        print(header_line) #-------------------------------------
        
        print("-" * len(header_line))
        
        num_rows = len(self.table)
        for i in range(num_rows):
            if i < self.m:
                if i < len(self.basis):
                    row_name = self.get_var_name(self.basis[i])
                else:
                    row_name = f"row_{i}"
            elif i == self.m:
                row_name = "Z"
            else:
                row_name = "M" if self.phase == 1 else ""
                if row_name == "":
                    continue
            
            cells = [row_name.center(col_width)] #basis_rows
            
            for j in range(num_cols + 1):
                if j < num_cols:
                    cells.append(self.format_row(self.table[i][j], col_width))
                else:
                    if j == num_cols: #b
                        cells.append(self.format_row(self.table[i][-1], col_width))
            
            print("".join(cells))
        
        print(f"{'='*80}\n")
    
    def select_main_col(self):
        
        if self.phase == 1:
            row = self.table[-1]
            num_cols = self.n + self.m
        else:
            row = self.table[-1]
            num_cols = self.n
        
        min_coef = None
        main_col = None
        
        for j in range(num_cols):
            if j not in self.basis:
                if min_coef is None or row[j] < min_coef:
                    min_coef = row[j]
                    main_col = j
        
        if main_col is not None and min_coef >= Fract(0):
            return None
        return main_col
    
    def select_main_row(self, main_col: int):

        min_ratio = None
        main_row = None
        
        for i in range(self.m):
            if self.table[i][main_col] > Fract(0):
                ratio = self.table[i][-1] / self.table[i][main_col]
                if min_ratio is None or ratio < min_ratio: #выб.минимальное
                    min_ratio = ratio
                    main_row = i
        
        return main_row
    
    def recalculate(self, main_row: int, main_col: int):

        main_elem = self.table[main_row][main_col]
        
        print(f"Главный элемент: строка {main_row+1} (переменная {self.get_var_name(self.basis[main_row])}), "f"столбец {self.get_var_name(main_col)}, значение = {main_elem}")
        
        main_row_copy = [self.table[main_row][j] for j in range(len(self.table[main_row]))]
        main_col_copy = [self.table[i][main_col] for i in range(len(self.table))]
        
        for i in range(len(self.table)):
            for j in range(len(self.table[i])):
                if i == main_row and j == main_col:
                    self.table[i][j] = Fract(1)
                elif i == main_row:
                    self.table[i][j] = main_row_copy[j] / main_elem
                elif j == main_col:
                    self.table[i][j] = Fract(0)
                else:
                    a_is = main_col_copy[i]
                    a_rj = main_row_copy[j]
                    self.table[i][j] = self.table[i][j] - (a_is * a_rj) / main_elem
        
        self.basis[main_row] = main_col
    
    def check_infeas(self):
        #True - несовместна
        if self.phase != 1:
            return False
        
        for i, var in enumerate(self.basis):
            if var >= self.n and self.table[i][-1] != Fract(0): #искусст.+ !=0
                can_exit = False
                for j in range(self.n + self.m):
                    if j not in self.basis and self.table[-1][j] < Fract(0): #не в базисе + <0
                        can_exit = True
                        break
                if not can_exit:
                    return True
        return False
    
    def check_negative_col(self, main_col: int):
        for i in range(self.m):
            if self.table[i][main_col] > Fract(0):
                return False
        return True
    
    def extract_sol(self):

        solution = [Fract(0) for _ in range(self.n)]

        for i, var in enumerate(self.basis):
            if var < self.n:
                solution[var] = self.table[i][-1]
        
        z_value = self.table[-1][-1]
        if self.flip_z:
            z_value = -z_value
        
        return solution, z_value
    
    def find_alternative_sol(self):

        saved_table = [row[:] for row in self.table]
        saved_basis = self.basis[:]
        
        z_row = self.table[-1]
        num_cols = self.n
        main_col = None
        for j in range(num_cols):
            if j not in self.basis and z_row[j] == Fract(0): #нашли 0 в z, не в базисе
                main_col = j
                break
        
        if main_col is None:
            return None, None
        
        main_row = self.select_main_row(main_col)
        
        if main_row is None:
            return None, None
        
        print(f"Вводим в базис переменную {self.get_var_name(main_col)} (коэффициент в Z = 0)")
        self.recalculate(main_row, main_col)
        
        solution2, _ = self.extract_sol()
        
        result_table = [row[:] for row in self.table]
        result_basis = self.basis[:]
        
        self.table = saved_table
        self.basis = saved_basis
        
        return solution2, (result_table, result_basis)
    
    def solve(self):
        while True:
            self.iteration += 1
            self.print_table()
            
            if self.phase == 1 and self.check_infeas():
                print("\nСИСТЕМА НЕСОВМЕСТНА! (нет отрицательных коэффициентов в M-строке, но в базисе всё ещё есть искусственные переменные)")
                return None, None, "infeasible"
            
            main_col = self.select_main_col()
            if main_col is None:
                if self.phase == 1:
                    print("\nВсе искусственные переменные вышли из базиса. Отбрасываем M-строку и столбцы искусственных переменных.\n")
                    self.phase = 2
                    
                    self.table.pop() #уменьшение таблицы-------------------------
                    new_table = []
                    for row in self.table:
                        new_row = row[:self.n] + [row[-1]]
                        new_table.append(new_row)
                    self.table = new_table
                    #------------------------------------------------------------
                    new_basis = []
                    for var in self.basis:
                        if var < self.n:
                            new_basis.append(var)
                    self.basis = new_basis
                    
                    self.artificial_cols_idx = []
                    
                    self.print_table()
                    continue
                else:
                    print("\nОптимальное решение найдено!")
                    break
            
            if self.check_negative_col(main_col):
                print("\nЗАДАЧА НЕОГРАНИЧЕНА! (В ведущем столбце нет положительных элементов: все значения в С.О. = - )")
                return None, None, "unbounded"
            
            main_row = self.select_main_row(main_col)
            
            self.recalculate(main_row, main_col)
        
        solution, z_value = self.extract_sol()
        
        z_row = self.table[-1]
        alternative = False
        for j in range(self.n):
            if j not in self.basis and z_row[j] == Fract(0):
                alternative = True
                break
        
        if alternative:
            return solution, z_value, "optimal_multiple"
        return solution, z_value, "optimal"


def read_system(filename: str):
    
    with open(filename, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    parts = lines[0].strip().split()
    c = []
    is_min = False
    for part in parts:
        if part == 'min':
            is_min = True
        elif part == 'max':
            is_min = False
        else:
            c.append(Fract(int(part)))
    
    A = []
    b = []
    for line in lines[1:]:
        line = line.strip()
        if '|' in line:
            left, right = line.split('|')
            left_nums = left.strip().split()
            row = []
            for x in left_nums:
                row.append(Fract(int(x)))
            
            right_val = Fract(int(right.strip()))
            
            if right_val < Fract(0):
                right_val = -right_val
                for j in range(len(row)):
                    row[j] = -row[j]
            
            A.append(row)
            b.append(right_val)
    
    return A, b, c, is_min

def main():

    A, b, c, is_min = read_system('./system/sys.txt')
    
    print("Исходная задача:")
    print(f"Z = ", end="")
    
    terms = []
    for i, coeff in enumerate(c):
        if coeff != Fract(0):
            if coeff > Fract(0) and i > 0:
                sign = "+"
            else:
                sign = ""
            if i == 0 and sign == "+":
                sign = ""
            terms.append(f"{sign}{coeff}·x_{i+1}")
            
    print(" ".join(terms) if terms else "0", end="")
    print(f" -> {'min' if is_min else 'max'}")


    print("\nОграничения:")

    for i, row in enumerate(A):
        terms = []
        for j, coeff in enumerate(row):
            if coeff != Fract(0):
                if coeff > Fract(0) and j > 0:
                    sign = "+"
                else:
                    sign = ""
                if j == 0 and sign == "+":
                    sign = ""
                terms.append(f"{sign}{coeff}·x_{j+1}")
        print(f"  {' '.join(terms)} = {b[i]}")

    solver = Mmethod(A, b, c, is_min)

    solution, z_value, status = solver.solve()


    if status == "optimal":
        print_solution(solution, z_value, c, is_min)

    elif status == "optimal_multiple":
        print("\nСуществуют альтернативные оптимальные решения!")
        
        z_row = solver.table[-1]
        zero_var = None

        for j in range(solver.n):
            if j not in solver.basis and z_row[j] == Fract(0):
                zero_var = f"x_{j+1}"
                break
        
        if zero_var:
            print(f"Небазисная переменная {zero_var} имеет нулевой коэффициент в Z-строке.")
            print("Находим второе базисное решение...\n")
        

        alt_solver = Mmethod(A, b, c, is_min)
        alt_solver.phase = 2
        alt_solver.table = [row[:] for row in solver.table]
        alt_solver.basis = solver.basis[:]
        alt_solver.n = solver.n
        alt_solver.m = solver.m
        alt_solver.flip_z = solver.flip_z
        alt_solver.original_c = solver.original_c[:]
        alt_solver.iteration = solver.iteration
        

        solution2, alt_data = alt_solver.find_alternative_sol()
        
        if solution2:

            if alt_data:
                alt_table, alt_basis = alt_data

                saved_table = alt_solver.table
                saved_basis = alt_solver.basis
                alt_solver.table = alt_table
                alt_solver.basis = alt_basis
                alt_solver.iteration += 1
                alt_solver.print_table()
                
                alt_solver.table = saved_table
                alt_solver.basis = saved_basis
            

            print_general_solution(solution, solution2, c, is_min)
        else:
            print("   Не удалось найти второе решение")
            print_solution(solution, z_value, c, is_min)

    elif status == "infeasible":
        print("\nОтвет: Система ограничений несовместна!")

    elif status == "unbounded":
        print("\nОтвет: Задача неограничена!")

if __name__ == "__main__":
    main()