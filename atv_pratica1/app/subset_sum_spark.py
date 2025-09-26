import time
import random
from pyspark.sql import SparkSession

# --------------------------------------------------------------------
# PARTE 1: O SOLVER EXECUTADO EM CADA WORKER
# Esta função resolve o problema para um sub-problema específico.
# Ela é executada de forma isolada em cada nó do cluster.
# --------------------------------------------------------------------
def solve_subset_sum_locally(numbers, target):
    """
    Função recursiva para resolver o problema da soma de subconjuntos.
    Retorna True se encontrar uma solução, False caso contrário.
    """
    # Função auxiliar interna para a recursão
    def find_solution(index, current_sum):
        # Caso base 1: encontramos a solução!
        if current_sum == target:
            return True
        # Caso base 2: excedemos o alvo ou passamos por todos os números
        if current_sum > target or index >= len(numbers):
            return False
        
        # Ramo 1: Tenta incluir o número atual
        if find_solution(index + 1, current_sum + numbers[index]):
            return True
            
        # Ramo 2: Tenta NÃO incluir o número atual
        if find_solution(index + 1, current_sum):
            return True
            
        return False

    return find_solution(0, 0)

# --------------------------------------------------------------------
# PARTE 2: O DRIVER SPARK
# Este é o código principal que orquestra o trabalho no cluster.
# --------------------------------------------------------------------
if __name__ == "__main__":
    spark = SparkSession.builder.appName("SubsetSumBenchmark").getOrCreate()
    sc = spark.sparkContext
    
    # --- Configuração do Problema ---
    # Aumente NUM_ELEMENTS para um problema mais difícil. Comece com ~35.
    # Se for muito rápido, aumente para 40. O crescimento é exponencial!
    NUM_ELEMENTS = 38
    # O alvo idealmente deve ser uma soma de alguns números aleatórios do conjunto
    TARGET_SUM = 10000 
    
    # Gera um conjunto grande de números aleatórios
    # Usamos uma semente para que os resultados sejam comparáveis entre execuções
    random.seed(42)
    full_number_set = [random.randint(1, 1000) for _ in range(NUM_ELEMENTS)]

    # A "profundidade" da divisão. Um valor de 12 cria 2^12 = 4096 sub-problemas.
    # Este é um bom número para distribuir em um cluster pequeno.
    SPLIT_DEPTH = 12
    
    # Separa o conjunto de números para a divisão inicial e o restante
    split_numbers = full_number_set[:SPLIT_DEPTH]
    remaining_numbers = full_number_set[SPLIT_DEPTH:]

    print(f"🔥 Iniciando benchmark do Subset Sum")
    print(f"   - Tamanho do conjunto: {NUM_ELEMENTS} números")
    print(f"   - Alvo: {TARGET_SUM}")
    print(f"   - Profundidade de divisão: {SPLIT_DEPTH} (criando {2**SPLIT_DEPTH} sub-problemas)")
    
    start_time = time.time()
    
    # --- Geração dos Sub-problemas ---
    sub_problems = []
    # Itera por todas as 2^N combinações dos primeiros N números
    for i in range(1 << SPLIT_DEPTH):
        current_sum = 0
        for j in range(SPLIT_DEPTH):
            # Verifica se o j-ésimo bit de i está ligado
            if (i >> j) & 1:
                current_sum += split_numbers[j]
        
        # Cria o sub-problema: (lista de números restantes, novo alvo)
        new_target = TARGET_SUM - current_sum
        if new_target > 0: # Só vale a pena explorar se o novo alvo for positivo
             sub_problems.append((remaining_numbers, new_target))

    print(f"   - Sub-problemas gerados. Distribuindo para o cluster...")

    # --- Paralelização com Spark ---
    # Cria um RDD com os sub-problemas
    problems_rdd = sc.parallelize(sub_problems, sc.defaultParallelism)
    
    # Mapeia a função de solver para cada sub-problema
    # O Spark enviará a função 'solve_subset_sum_locally' para cada worker
    results_rdd = problems_rdd.map(lambda p: solve_subset_sum_locally(p[0], p[1]))
    
    # Filtra apenas os resultados que encontraram uma solução (True)
    solutions_rdd = results_rdd.filter(lambda found: found)
    
    # Executa a computação. O take(1) é uma otimização: o Spark para
    # assim que encontrar o primeiro resultado.
    found_solution = solutions_rdd.take(1)
    
    end_time = time.time()
    
    # --- Apresentação dos Resultados ---
    total_time = end_time - start_time
    
    if found_solution:
        print("\n✅ Solução encontrada!")
    else:
        print("\n❌ Nenhuma solução encontrada para o subconjunto.")
        
    print(f"⏱️  Tempo total de execução: {total_time:.4f} segundos")
    
    spark.stop()