import pandas as pd
import numpy as np 
import matplotlib.pyplot as plt
import seaborn as sns
import unicodedata
import re
import os
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

df = pd.read_csv("Datos.csv")

def clear_dataset(df):
    """
    Data set cleaner
    """
    
    
    print("INICIANDO LIMPIEZA DEL DATASET")
    
    print(f"Registros iniciales: {len(df)}")
    print("\n1. RESUMEN INICIAL:")
    print(df.info())
    print("\nValores nulos por columna:")
    print(df.isnull().sum())
    
    # Crear copia del dataframe
    df_clean = df.copy()
    
    # 1. CORREGIR FECHAS
    
    print("\n" + "=" * 60)
    print("1. CORREGIR FECHAS")
    
    
    # Convertir columna Fecha a datetime, forzando errores
    df_clean['Fecha'] = pd.to_datetime(df_clean['Fecha'], errors='coerce')
    
    # Mostrar fechas problemáticas
    fechas_invalidas = df_clean[df_clean['Fecha'].isnull()]
    if not fechas_invalidas.empty:
        print(f"Fechas inválidas encontradas: {len(fechas_invalidas)}")
        print(fechas_invalidas[['Fecha']].head())
    
    # Definir rango de fechas válido (ajusta según tu contexto)
    fecha_min = df['Fecha'].min()  
    fecha_max = df['Fecha'].max()  
    
    # Identificar fechas fuera de rango
    fechas_fuera_rango = df_clean[
        (df_clean['Fecha'] < fecha_min) | 
        (df_clean['Fecha'] > fecha_max)
    ]
    
    if not fechas_fuera_rango.empty:
        print(f"\nFechas fuera del rango {fecha_min.date()} a {fecha_max.date()}: {len(fechas_fuera_rango)}")
        print(fechas_fuera_rango[['Fecha']].head())
        # Opción: eliminar o imputar
        df_clean = df_clean[
            (df_clean['Fecha'] >= fecha_min) & 
            (df_clean['Fecha'] <= fecha_max)
        ]
    
    
    # 2. NORMALIZAR TEXTO (quitar acentos, espacios, mayúsculas)
    
    print("\n" + "=" * 60)
    print("2. NORMALIZAR TEXTO")
    
    
    def normalizar_texto(texto):
        if pd.isna(texto):
            return texto
        # Convertir a string
        texto = str(texto)
        # Quitar acentos
        texto = ''.join(
            c for c in unicodedata.normalize('NFD', texto)
            if unicodedata.category(c) != 'Mn'
        )
        # Minúsculas y quitar espacios extra
        texto = texto.lower().strip()
        # Reemplazar múltiples espacios por uno solo
        texto = re.sub(r'\s+', ' ', texto)
        return texto
    
    # Columnas de texto a normalizar
    columnas_texto = ['Producto', 'Tipo_Producto', 'Ciudad', 'Pais', 
                     'Tipo_Venta', 'Tipo_Cliente']
    
    for col in columnas_texto:
        if col in df_clean.columns:
            antes = df_clean[col].head(3).tolist()
            df_clean[col] = df_clean[col].apply(normalizar_texto)
            despues = df_clean[col].head(3).tolist()
            print(f"{col}: {antes} -> {despues}")
    
    # Caso específico para Ciudad (hay espacios y mayúsculas inconsistentes)
    print("\nCiudades normalizadas:")
    print(df_clean['Ciudad'].unique()[:10])
    
    
    # 3. ELIMINAR DUPLICADOS
    
    print("\n" + "=" * 60)
    print("3. ELIMINAR DUPLICADOS")
    
    
    duplicados = df_clean.duplicated().sum()
    print(f"Registros duplicados encontrados: {duplicados}")
    
    if duplicados > 0:
        print("\nEjemplos de registros duplicados:")
        dup_examples = df_clean[df_clean.duplicated(keep=False)].head(5)
        print(dup_examples)
        
        # Eliminar duplicados manteniendo el primero
        df_clean = df_clean.drop_duplicates()
        print(f"\nRegistros después de eliminar duplicados: {len(df_clean)}")
    
    
    # 4. TRATAR VALORES NULOS
    
    print("\n" + "=" * 60)
    print("4. TRATAR VALORES NULOS")
    
    
    # Verificar nulos por columna
    nulos_por_columna = df_clean.isnull().sum()
    columnas_con_nulos = nulos_por_columna[nulos_por_columna > 0]
    
    if not columnas_con_nulos.empty:
        print("Columnas con valores nulos:")
        for col, cantidad in columnas_con_nulos.items():
            print(f"  - {col}: {cantidad} nulos ({cantidad/len(df_clean)*100:.2f}%)")
        
        # Estrategias específicas por columna
        print("\nEstrategias de imputación:")
        
        # Para Fecha: eliminar (o imputar con fecha específica)
        if 'Fecha' in columnas_con_nulos:
            antes = len(df_clean)
            df_clean = df_clean.dropna(subset=['Fecha'])
            despues = len(df_clean)
            print(f"  - Fecha: Eliminados {antes - despues} registros sin fecha")
        
        # Para columnas categóricas: usar moda o 'desconocido'
        columnas_categoricas = ['Producto', 'Tipo_Producto', 'Ciudad', 'Pais', 
                               'Tipo_Venta', 'Tipo_Cliente']
        
        for col in columnas_categoricas:
            if col in df_clean.columns and col in columnas_con_nulos:
                moda = df_clean[col].mode()
                if not moda.empty:
                    df_clean[col] = df_clean[col].fillna(moda[0])
                    print(f"  - {col}: Imputado con '{moda[0]}'")
                else:
                    df_clean[col] = df_clean[col].fillna('desconocido')
                    print(f"  - {col}: Imputado con 'desconocido'")
        
        # Para columnas numéricas: usar mediana o 0
        columnas_numericas = ['Cantidad', 'Precio_Unitario', 'Descuento', 
                             'Costo_Envio', 'Total']
        
        for col in columnas_numericas:
            if col in df_clean.columns and col in columnas_con_nulos:
                mediana = df_clean[col].median()
                df_clean[col] = df_clean[col].fillna(mediana)
                print(f"  - {col}: Imputado con mediana {mediana:.2f}")
    
    else:
        print("No hay valores nulos en el dataset.")
    
    
    # 5. CORREGIR VALORES NEGATIVOS EN VENTAS
    
    print("\n" + "=" * 60)
    print("5. CORREGIR VALORES NEGATIVOS")
    
    
    # Identificar ventas con montos menores a cero
    columnas_monetarias = ['Precio_Unitario', 'Descuento', 'Costo_Envio', 'Total']
    
    for col in columnas_monetarias:
        if col in df_clean.columns:
            negativos = (df_clean[col] < 0).sum()
            if negativos > 0:
                print(f"{col}: {negativos} valores negativos encontrados")
                # Convertir a valor absoluto (o eliminar según necesidad)
                df_clean[col] = df_clean[col].abs()
                print(f"  -> Convertidos a valor absoluto")
    
    # Verificar que Total sea consistente
    if all(col in df_clean.columns for col in ['Cantidad', 'Precio_Unitario', 'Descuento', 'Costo_Envio', 'Total']):
        # Calcular Total esperado
        df_clean['Total_Calculado'] = (
            df_clean['Cantidad'] * df_clean['Precio_Unitario'] * (1 - df_clean['Descuento']) + 
            df_clean['Costo_Envio']
        )
        
        # Identificar inconsistencias
        inconsistencias = np.abs(df_clean['Total'] - df_clean['Total_Calculado']) > 0.01
        if inconsistencias.any():
            print(f"\nInconsistencias en cálculo del Total: {inconsistencias.sum()} registros")
            print("Muestra de inconsistencias:")
            muestra = df_clean[inconsistencias][['Cantidad', 'Precio_Unitario', 'Descuento', 
                                                'Costo_Envio', 'Total', 'Total_Calculado']].head(3)
            print(muestra)
            
            # Corregir usando el cálculo
            df_clean['Total'] = df_clean['Total_Calculado'].round(2)
        
        # Eliminar columna temporal
        df_clean = df_clean.drop('Total_Calculado', axis=1, errors='ignore')
    
    
    # 6. CORREGIR CLIENTES SIN REGIÓN (PAÍS/CIUDAD)
    
    print("\n" + "=" * 60)
    print("6. CORREGIR CLIENTES SIN REGIÓN")
    
    
    # Identificar registros sin ciudad o país
    sin_ciudad = df_clean['Ciudad'].isnull().sum()
    sin_pais = df_clean['Pais'].isnull().sum()
    
    print(f"Registros sin ciudad: {sin_ciudad}")
    print(f"Registros sin país: {sin_pais}")
    
    # También verificar valores vacíos o 'desconocido'
    ciudad_vacia = (df_clean['Ciudad'].fillna('') == '').sum()
    pais_vacio = (df_clean['Pais'].fillna('') == '').sum()
    
    print(f"Ciudades vacías/desconocidas: {ciudad_vacia}")
    print(f"Países vacíos/desconocidos: {pais_vacio}")
    
    # Opción: eliminar registros sin información geográfica
    if sin_ciudad > 0 or sin_pais > 0:
        antes = len(df_clean)
        df_clean = df_clean.dropna(subset=['Ciudad', 'Pais'])
        despues = len(df_clean)
        print(f"\nEliminados {antes - despues} registros sin información geográfica")
    
    
    # 7. VALIDACIÓN FINAL Y ESTADÍSTICAS
    
    print("\n" + "=" * 60)
    print("7. VALIDACIÓN FINAL")
    
    
    print(f"Registros finales: {len(df_clean)}")
    print(f"Registros eliminados: {len(df) - len(df_clean)}")
    print(f"Porcentaje de datos conservados: {len(df_clean)/len(df)*100:.2f}%")
    
    print("\nResumen de datos limpios:")
    print(df_clean.info())
    
    print("\nValores nulos finales:")
    print(df_clean.isnull().sum())
    
    print("\nEstadísticas descriptivas:")
    print(df_clean.describe())
    
    # Verificar tipos de datos únicos
    print("\nValores únicos por columna categórica:")
    columnas_cat = ['Producto', 'Tipo_Producto', 'Pais', 'Tipo_Venta', 'Tipo_Cliente']
    for col in columnas_cat:
        if col in df_clean.columns:
            print(f"{col}: {df_clean[col].nunique()} valores únicos")
            print(f"  {df_clean[col].unique()[:5]}")
    
    return df_clean

def guardar_dataset(df, nombre_archivo='dataset_limpio.csv'):
    """
    Guardar el dataset limpio en diferentes formatos
    """
    print("GUARDANDO DATASET LIMPIO")
    
    
    # Guardar como CSV
    df.to_csv(nombre_archivo, index=False, encoding='utf-8')
    print(f"Dataset guardado como {nombre_archivo}")
    
    # Opcional: guardar como Excel
    try:
        excel_nombre = nombre_archivo.replace('.csv', '.xlsx')
        df.to_excel(excel_nombre, index=False)
        print(f"Dataset guardado como {excel_nombre}")
    except Exception as e:
        print(f"No se pudo guardar como Excel: {e}")
    
    return nombre_archivo

def crear_graficos_control(df_original, df_limpio):
    """
    Crear gráficos para comparar antes y después de la limpieza
    """
    print("\n" + "=" * 60)
    print("GRÁFICOS DE CONTROL DE CALIDAD")
    
    
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    
    # 1. Distribución de fechas
    axes[0, 0].hist(df_original['Fecha'].dropna(), alpha=0.5, label='Original', bins=30)
    axes[0, 0].hist(df_limpio['Fecha'], alpha=0.5, label='Limpio', bins=30)
    axes[0, 0].set_title('Distribución de Fechas')
    axes[0, 0].legend()
    axes[0, 0].set_xlabel('Fecha')
    axes[0, 0].set_ylabel('Frecuencia')
    
    # 2. Distribución de montos totales
    axes[0, 1].boxplot([df_original['Total'].dropna(), df_limpio['Total']], 
                      labels=['Original', 'Limpio'])
    axes[0, 1].set_title('Distribución de Montos Totales')
    axes[0, 1].set_ylabel('Total')
    
    # 3. Conteo por país
    paises_original = df_original['Pais'].value_counts().head(5)
    paises_limpio = df_limpio['Pais'].value_counts().head(5)
    
    x = np.arange(len(paises_original))
    width = 0.35
    axes[1, 0].bar(x - width/2, paises_original.values, width, label='Original')
    axes[1, 0].bar(x + width/2, paises_limpio.values, width, label='Limpio')
    axes[1, 0].set_title('Top 5 Países (Antes/Después)')
    axes[1, 0].set_xticks(x)
    axes[1, 0].set_xticklabels(paises_original.index, rotation=45)
    axes[1, 0].legend()
    axes[1, 0].set_ylabel('Cantidad de Ventas')
    
    # 4. Tipo de cliente
    cliente_original = df_original['Tipo_Cliente'].value_counts()
    cliente_limpio = df_limpio['Tipo_Cliente'].value_counts()
    
    axes[1, 1].pie(cliente_limpio.values, labels=cliente_limpio.index, autopct='%1.1f%%')
    axes[1, 1].set_title('Distribución de Tipos de Cliente (Limpio)')
    
    plt.tight_layout()
    plt.savefig('control_calidad_limpieza.png', dpi=100, bbox_inches='tight')
    print("Gráficos guardados como 'control_calidad_limpieza.png'")
    plt.show()