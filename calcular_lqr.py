import numpy as np
import scipy.linalg as la


def main():
    print("--- CÁLCULO DE PARÁMETROS FÍSICOS ---")
    # Datos crudos del hardware
    M = 1.1  # Masa en kg
    a = 0.21  # Largo en m
    b = 0.25  # Ancho en m
    tau = 0.1  # Constante de tiempo en segundos
    rpm_max = 151.0  # RPM a máximo voltaje
    v_max = 8.4  # Voltaje máximo en V

    # 1. Momento de Inercia (J)
    J = (1.0 / 12.0) * M * (a**2 + b**2)
    print(f"Momento de Inercia (J): {J:.6f} kg*m^2")

    # 2. Coeficiente de Fricción (b_fric)
    b_fric = J / tau
    print(f"Coeficiente de fricción (b_fric): {b_fric:.6f} N*m*s/rad")

    # 3. Constante del Motor (Km)
    omega_max = rpm_max * (2.0 * np.pi / 60.0)  # Conversión RPM a rad/s
    Km = v_max / omega_max
    print(f"Velocidad angular máxima: {omega_max:.4f} rad/s")
    print(f"Constante del motor (Km): {Km:.4f} V*s/rad\n")

    print("--- MATRICES EN ESPACIO DE ESTADOS ---")
    # 4. Matrices del Sistema (x' = Ax + Bu)
    # x = [theta, omega]^T, u = [Vs]
    A = np.array([[0, 1], [0, -b_fric / J]])

    B = np.array([[0], [Km / J]])

    print("Matriz A (Dinámica del sistema):")
    print(np.round(A, 4))
    print("\nMatriz B (Matriz de entrada):")
    print(np.round(B, 4), "\n")

    print("--- RESOLUCIÓN LQR ---")
    # 5. Matrices de Ponderación (Castigo)
    Q = np.diag(
        [100, 1]
    )  # Prioriza corregir el error de ángulo (100) frente a la velocidad (1)
    R = np.array([[0.1]])  # Costo bajo de energía (permite uso agresivo de los motores)

    # Resolver la Ecuación Algebraica de Riccati en Tiempo Continuo (CARE)
    # A^T P + P A - P B R^-1 B^T P + Q = 0
    P = la.solve_continuous_are(A, B, Q, R)

    print("Matriz P (Solución de Riccati):")
    print(np.round(P, 4), "\n")

    # Calcular la matriz de ganancias óptimas K = R^-1 B^T P
    R_inv = np.linalg.inv(R)
    K = R_inv.dot(B.T).dot(P)

    print("=== RESULTADOS FINALES: GANANCIAS LQR ===")
    print(f"K1 (Ganancia para el error de Ángulo): {K[0][0]:.4f}")
    print(f"K2 (Ganancia para la Velocidad Angular): {K[0][1]:.4f}")
    print("=========================================")


if __name__ == "__main__":
    main()
