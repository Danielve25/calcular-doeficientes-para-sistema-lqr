import numpy as np
import scipy.linalg as la


def main():

    print("=" * 72)
    print("       MODELO MOTOR DC + CARRO DIFERENCIAL + LQR")
    print("=" * 72)

    # ==========================================================
    # 1. DATOS FISICOS DEL CARRO
    # ==========================================================

    M = 1.10  # Masa total del carro [kg]

    a = 0.21  # Largo del carro [m]
    b = 0.25  # Ancho del carro [m]

    # ----------------------------------------------------------
    # Ruedas motrices
    # ----------------------------------------------------------

    r = 0.0312  # Radio de una rueda motriz [m]

    L = 0.16  # Distancia entre centros de las
    # dos ruedas motrices [m]

    masa_rueda = 0.046  # Masa de UNA rueda motriz [kg]

    # ----------------------------------------------------------
    # Cuatro ruedas de apoyo
    # ----------------------------------------------------------

    NUM_RUEDAS_APOYO = 4

    masa_rueda_apoyo = 0.00039  # Masa de una rueda de apoyo [kg]

    radio_rueda_apoyo = 0.0055  # Radio de una rueda de apoyo [m]

    # ==========================================================
    # 2. DATOS REALES DEL MOTOR LEGO SPIKE L
    # ==========================================================

    # Datos de la ficha del motor:
    #
    # Voltaje              = 9 V
    # Velocidad             = 156 RPM
    # Potencia mecánica     = 1.38 W
    # Eficiencia            = 35 %
    # Corriente sin carga   = 110 mA
    # Corriente de bloqueo  = 1800 mA
    # Par indicado          = 8.47 N*cm
    #
    # La rueda está conectada directamente al eje del motor.

    V_ESPECIFICACION = 9.0  # [V]

    V_SPIKE = 8.4  # [V]

    RPM_9V = 156.0  # [RPM]

    P_MEC_9V = 1.38  # Potencia mecánica [W]

    EFICIENCIA = 0.35  # 35 %

    I_NO_LOAD = 0.110  # [A]

    I_STALL = 1.800  # [A]

    TORQUE_9V_NCM = 8.47  # [N*cm]

    # Como la rueda está directamente en el eje:
    RELACION_TRANSMISION = 1.0

    # ==========================================================
    # 3. PARAMETROS DEL LQR
    # ==========================================================

    Q_THETA = 100.0  # Penalización del error angular

    Q_OMEGA = 1.0  # Penalización de velocidad angular

    R_CONTROL = 0.1  # Penalización del esfuerzo de control

    # ==========================================================
    # 4. FRICCION MECANICA
    # ==========================================================

    # Aproximación inicial.
    #
    # Después puede obtenerse experimentalmente.

    TAU_FRICCION = 0.10  # [s]

    # ==========================================================
    # 5. VELOCIDAD DEL MOTOR A 9 V
    # ==========================================================

    omega_nom_9V = RPM_9V * 2.0 * np.pi / 60.0

    print("\n--- VELOCIDAD DEL MOTOR ---")

    print(f"RPM a 9 V = " f"{RPM_9V:.4f} RPM")

    print(f"Omega a 9 V = " f"{omega_nom_9V:.6f} rad/s")

    # ==========================================================
    # 6. VELOCIDAD ESTIMADA A 8.4 V
    # ==========================================================

    # Aproximación lineal:
    #
    # RPM proporcional al voltaje.

    RPM_84V = RPM_9V * V_SPIKE / V_ESPECIFICACION

    omega_nom_84V = RPM_84V * 2.0 * np.pi / 60.0

    print(f"RPM estimadas a 8.4 V = " f"{RPM_84V:.6f} RPM")

    print(f"Omega estimada a 8.4 V = " f"{omega_nom_84V:.6f} rad/s")

    # ==========================================================
    # 7. PAR DEL MOTOR EN EL PUNTO DE ESPECIFICACION
    # ==========================================================

    # Conversión:
    #
    # 1 N*cm = 0.01 N*m

    torque_nom = TORQUE_9V_NCM * 0.01

    # Comprobación con:
    #
    # P = T * omega

    torque_por_potencia = P_MEC_9V / omega_nom_9V

    print("\n--- PAR DEL MOTOR ---")

    print(f"Par de ficha = " f"{torque_nom:.8f} N*m")

    print(f"Par calculado con P/omega = " f"{torque_por_potencia:.8f} N*m")

    # ==========================================================
    # 8. POTENCIA ELECTRICA Y CORRIENTE NOMINAL
    # ==========================================================

    P_ELEC_9V = P_MEC_9V / EFICIENCIA

    I_NOM = P_ELEC_9V / V_ESPECIFICACION

    print("\n--- PUNTO NOMINAL ---")

    print(f"Potencia eléctrica = " f"{P_ELEC_9V:.6f} W")

    print(f"Corriente nominal estimada = " f"{I_NOM:.6f} A")

    # ==========================================================
    # 9. RESISTENCIA ELECTRICA DEL MOTOR
    # ==========================================================

    # En bloqueo:
    #
    # V = R*I

    R_motor = V_ESPECIFICACION / I_STALL

    print("\n--- PARAMETROS ELECTRICOS ---")

    print(f"R_motor = " f"{R_motor:.6f} ohm")

    # ==========================================================
    # 10. CONSTANTE Ke
    # ==========================================================

    # Modelo:
    #
    # V = R*I + Ke*omega
    #
    # En vacío:
    #
    # Ke = (V - R*I0) / omega0

    Ke = (V_ESPECIFICACION - R_motor * I_NO_LOAD) / omega_nom_9V

    print(f"Ke = " f"{Ke:.8f} V*s/rad")

    # ==========================================================
    # 11. CONSTANTE Kt
    # ==========================================================

    # Para estimar Kt usamos:
    #
    # T ~= Kt * (I - I0)
    #
    # por lo que:
    #
    # Kt ~= T / (I_nom - I0)

    corriente_util = I_NOM - I_NO_LOAD

    Kt = torque_nom / corriente_util

    print(f"Kt = " f"{Kt:.8f} N*m/A")

    # ==========================================================
    # 12. INFORMACION DEL MOTOR
    # ==========================================================

    print("\n--- CONSTANTES DEL MOTOR ---")

    print(f"Kt = {Kt:.8f} N*m/A")

    print(f"Ke = {Ke:.8f} V*s/rad")

    print("\nKt y Ke son estimaciones obtenidas " "de los datos de la ficha.")

    # ==========================================================
    # 13. CORRIENTE DE BLOQUEO A 8.4 V
    # ==========================================================

    I_STALL_84V = V_SPIKE / R_motor

    # ==========================================================
    # 14. PAR DE BLOQUEO ESTIMADO A 8.4 V
    # ==========================================================

    TORQUE_STALL_84V = Kt * I_STALL_84V

    print("\n--- OPERACION A 8.4 V ---")

    print(f"Corriente de bloqueo estimada = " f"{I_STALL_84V:.6f} A")

    print(f"Par de bloqueo estimado = " f"{TORQUE_STALL_84V:.8f} N*m")

    # ==========================================================
    # 15. MOMENTO DE INERCIA DEL CUERPO
    # ==========================================================

    # Aproximación del carro como prisma rectangular:
    #
    # J = 1/12 * M * (a² + b²)

    J_cuerpo = (1.0 / 12.0) * M * (a**2 + b**2)

    # ==========================================================
    # 16. INERCIA DE LAS RUEDAS MOTRICES
    # ==========================================================

    # Cada rueda:
    #
    # J = 1/2 * m * r²

    J_rueda_motriz = 0.5 * masa_rueda * r**2

    J_ruedas_motrices = 2.0 * J_rueda_motriz

    # ==========================================================
    # 17. INERCIA DE LAS RUEDAS DE APOYO
    # ==========================================================

    J_rueda_apoyo = 0.5 * masa_rueda_apoyo * radio_rueda_apoyo**2

    J_ruedas_apoyo = NUM_RUEDAS_APOYO * J_rueda_apoyo

    # ==========================================================
    # 18. INERCIA TOTAL DEL CARRO
    # ==========================================================

    J = J_cuerpo + J_ruedas_motrices + J_ruedas_apoyo

    print("\n--- INERCIA ---")

    print(f"J cuerpo          = " f"{J_cuerpo:.8f} kg*m²")

    print(f"J ruedas motrices = " f"{J_ruedas_motrices:.8f} kg*m²")

    print(f"J ruedas apoyo    = " f"{J_ruedas_apoyo:.8f} kg*m²")

    print(f"J TOTAL           = " f"{J:.8f} kg*m²")

    # ==========================================================
    # 19. FRICCION MECANICA
    # ==========================================================

    b_mecanica = J / TAU_FRICCION

    print(f"\nb mecánica = " f"{b_mecanica:.8f} N*m*s/rad")

    # ==========================================================
    # 20. MODELO MOTOR DC
    # ==========================================================

    # V = R*I + Ke*omega
    #
    # T = Kt*I
    #
    # Entonces:
    #
    # T = (Kt/R)*V
    #     - (Kt*Ke/R)*omega

    K_motor_V = Kt / R_motor

    b_electrico_motor = Kt * Ke / R_motor

    print("\n--- MODELO MOTOR DC ---")

    print(f"Kt/R = " f"{K_motor_V:.8f} N*m/V")

    print(f"Kt*Ke/R = " f"{b_electrico_motor:.8f} " f"N*m*s/rad")

    # ==========================================================
    # 21. CINEMATICA DEL GIRO DIFERENCIAL
    # ==========================================================

    # Para un giro sobre el propio eje:
    #
    # v_der = +v
    # v_izq = -v
    #
    # omega_carro =
    # (v_der - v_izq) / L
    #
    # omega_carro = 2v/L
    #
    # Como:
    #
    # v = r*omega_rueda
    #
    # entonces:
    #
    # omega_rueda =
    # omega_carro * L/(2r)

    factor_velocidad_rueda = L / (2.0 * r)

    # ==========================================================
    # 22. TORQUE DE GIRO DEL CARRO
    # ==========================================================

    # Cada rueda:
    #
    # F = T/r
    #
    # Brazo = L/2
    #
    # Las dos ruedas generan el mismo sentido de giro:
    #
    # T_yaw = T_motor * L/r

    factor_torque_yaw = L / r

    print("\n--- GIRO DIFERENCIAL ---")

    print(f"L/r = " f"{factor_torque_yaw:.8f}")

    print(f"L/(2r) = " f"{factor_velocidad_rueda:.8f}")

    # ==========================================================
    # 23. GANANCIA DE TORQUE DEL GIRO
    # ==========================================================

    # T_yaw/V = (Kt/R)*(L/r)

    B_torque = K_motor_V * factor_torque_yaw

    # ==========================================================
    # 24. AMORTIGUAMIENTO ELECTRICO DEL GIRO
    # ==========================================================

    # La velocidad de la rueda depende de:
    #
    # omega_rueda =
    # omega_carro * L/(2r)

    b_electrico_yaw = (
        2.0 * b_electrico_motor * factor_torque_yaw * factor_velocidad_rueda
    )

    # ==========================================================
    # 25. AMORTIGUAMIENTO TOTAL
    # ==========================================================

    b_total = b_mecanica + b_electrico_yaw

    print("\n--- DINAMICA DEL CARRO ---")

    print(f"B torque = " f"{B_torque:.8f}")

    print(f"b eléctrico yaw = " f"{b_electrico_yaw:.8f}")

    print(f"b total = " f"{b_total:.8f}")

    # ==========================================================
    # 26. MODELO EN ESPACIO DE ESTADOS
    # ==========================================================

    # Estado:
    #
    # x =
    #
    # [ theta ]
    # [ omega ]
    #
    #
    # theta_dot = omega
    #
    # omega_dot =
    # -(b/J)*omega
    # +
    # (B/J)*u
    #
    # Donde:
    #
    # u = voltaje equivalente de control [V]

    A = np.array([[0.0, 1.0], [0.0, -b_total / J]])

    B = np.array([[0.0], [B_torque / J]])

    print("\n--- ESPACIO DE ESTADOS ---")

    print("\nMatriz A:")
    print(np.round(A, 8))

    print("\nMatriz B:")
    print(np.round(B, 8))

    # ==========================================================
    # 27. MATRICES DE PONDERACION
    # ==========================================================

    Q = np.diag([Q_THETA, Q_OMEGA])

    R_lqr = np.array([[R_CONTROL]])

    print("\n--- LQR ---")

    print("\nQ:")
    print(Q)

    print("\nR:")
    print(R_lqr)

    # ==========================================================
    # 28. ECUACION ALGEBRAICA DE RICCATI
    # ==========================================================

    P = la.solve_continuous_are(A, B, Q, R_lqr)

    print("\nMatriz P:")
    print(np.round(P, 8))

    # ==========================================================
    # 29. GANANCIA OPTIMA LQR
    # ==========================================================

    K = np.linalg.inv(R_lqr) @ B.T @ P

    K1 = K[0, 0]
    K2 = K[0, 1]

    # ==========================================================
    # 30. SISTEMA EN LAZO CERRADO
    # ==========================================================

    A_cerrado = A - B @ K

    polos = np.linalg.eigvals(A_cerrado)

    # ==========================================================
    # 31. CONVERSION DE LA ACCION LQR A PYBRICKS
    # ==========================================================

    # El LQR calcula:
    #
    # u [V]
    #
    # Pybricks recibe:
    #
    # duty [%]
    #
    # Según Motor.dc():
    #
    # -100 <= duty <= 100
    #
    # Modelo aproximado:
    #
    # V_motor = duty/100 * V_SPIKE
    #
    # Por lo tanto:
    #
    # duty = u/V_SPIKE * 100

    K1_DUTY = K1 * 100.0 / V_SPIKE

    K2_DUTY = K2 * 100.0 / V_SPIKE

    # ==========================================================
    # 32. RESULTADOS
    # ==========================================================

    print("\n")
    print("=" * 72)
    print("                      RESULTADOS")
    print("=" * 72)

    print("\n--- MOTOR ---")

    print(f"RPM @ 9 V = " f"{RPM_9V:.6f}")

    print(f"RPM estimadas @ 8.4 V = " f"{RPM_84V:.6f}")

    print(f"I vacío = " f"{I_NO_LOAD:.6f} A")

    print(f"I nominal estimada = " f"{I_NOM:.6f} A")

    print(f"I bloqueo = " f"{I_STALL:.6f} A")

    print(f"R motor = " f"{R_motor:.8f} ohm")

    print(f"Ke = " f"{Ke:.8f} V*s/rad")

    print(f"Kt = " f"{Kt:.8f} N*m/A")

    print("\n--- CARRO ---")

    print(f"J total = " f"{J:.8f} kg*m²")

    print(f"b total = " f"{b_total:.8f} N*m*s/rad")

    print("\n--- MATRICES ---")

    print("\nA =")
    print(np.round(A, 8))

    print("\nB =")
    print(np.round(B, 8))

    print("\nP =")
    print(np.round(P, 8))

    print("\n--- GANANCIAS LQR ---")

    print(f"K1 = {K1:.8f}")

    print(f"K2 = {K2:.8f}")

    print("\n--- POLOS DE LAZO CERRADO ---")

    for polo in polos:
        print(f"{polo:.8f}")

    print("\n--- LEY LQR EN VOLTIOS ---")

    print("u = K1 * error_angulo - K2 * omega")

    print("\n--- CONVERSION A PYBRICKS ---")

    print("duty = (u / 8.4) * 100")

    print(f"K1_DUTY = {K1_DUTY:.8f} %/grado")

    print(f"K2_DUTY = {K2_DUTY:.8f} %/(rad/s)")

    print("\n--- CODIGO DIRECTO PARA PYBRICKS ---")

    print("u = K1 * error - K2 * omega")

    print("duty = (u / 8.4) * 100")

    print("duty = max(-100, min(100, duty))")

    print("motor_der.dc(duty)")

    print("motor_izq.dc(-duty)")

    print("=" * 72)


if __name__ == "__main__":
    main()
