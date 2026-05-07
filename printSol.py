from fract import Fract

def print_solution(solution, z_value, original_c, is_min):

    print("\n" + "="*60)
    print("РЕЗУЛЬТАТ:")
    print("="*60)
    
    sol_str = "(" + ";".join(str(val) for val in solution) + ")"
    
    terms = []
    for i, val in enumerate(solution):
        if val != Fract(0):
            coeff = original_c[i]
            terms.append(f"{coeff}·{val}")
    
    opt_type = "min" if is_min else "max"
    
    if terms:
        z_expr = " + ".join(terms)
    else:
        z_expr = "0"
    
    print(f"Оптимальное решение: x = {sol_str}")
    print(f"Z({opt_type}) = Z{sol_str} = {z_expr} = {z_value}")


def print_general_solution(solution1, solution2, original_c, is_min):

    opt_type = "min" if is_min else "max"
    
    print("\n" + "="*70)
    print("ОБЩИЙ ВИД ОПТИМАЛЬНЫХ РЕШЕНИЙ")
    print("="*70)
    
    print(f"X₁ = ({'; '.join(str(x) for x in solution1)})")
    print(f"X₂ = ({'; '.join(str(x) for x in solution2)})")
    
    print(f"\nX* = (1-λ)·X₁ + λ·X₂, где λ ∈ [0, 1]")
    
    form = "("
    for i in range(len(solution1)):
        coeff1 = solution1[i]
        coeff2 = solution2[i]
        if coeff1 == coeff2:
            form += f"{coeff1}"
        elif coeff1 == Fract(0):
            form += f"{coeff2}·λ"
        elif coeff2 == Fract(0):
            form += f"{coeff1} - {coeff1}·λ"
        else:
            diff = coeff2 - coeff1
            if diff > Fract(0):
                form += f"{coeff1} + {diff}·λ"
            else:
                form += f"{coeff1} - {abs(diff)}·λ"
        
        if i < len(solution1) - 1:
            form += "; "
    form += ")"
    
    print(f"\nX* = {form}")
    
    print("\n" + "-"*70)
    
    z1 = Fract(0)
    z2 = Fract(0)
    for i in range(len(solution1)):
        z1 = z1 + original_c[i] * solution1[i]
        z2 = z2 + original_c[i] * solution2[i]
    
    print(f"λ = 0 → X = X₁ = ({'; '.join(str(x) for x in solution1)})")
    print(f"        Z({opt_type}) = {z1}")
    print(f"λ = 1 → X = X₂ = ({'; '.join(str(x) for x in solution2)})")
    print(f"Z({opt_type}) = {z2}")
