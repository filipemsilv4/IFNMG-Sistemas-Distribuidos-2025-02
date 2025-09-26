# Makefile

# --- Configurações ---
IMAGE_NAME := meu-spark-cluster
IMAGE_TAG  := latest
MASTER_CONTAINER_NAME := spark-master
SLAVE_CONTAINER_NAME  := spark-slave

HOST_IP := $(shell ifconfig | grep "inet " | grep -v 127.0.0.1 | awk '{print $$2}')
MASTER_IP ?= $(HOST_IP)

# --- Comandos ---

.PHONY: build master master-and-slave slave benchmark-single benchmark-cluster clean help

help:
	@echo "Comandos disponíveis:"
	@echo "  make build               -> Constrói a imagem Docker do Spark."
	@echo "  make master              -> Inicia o contêiner do Spark Master APENAS."
	@echo "  make master-and-slave    -> Inicia o Master e um Slave na mesma máquina."
	@echo "  make slave MASTER_IP=... -> Inicia um Spark Slave conectando a um master."
	@echo "  make benchmark-single    -> Roda o teste em modo 'máquina isolada' (local[*])."
	@echo "  make benchmark-cluster   -> Roda o teste no cluster completo."
	@echo "  make clean               -> Para e remove todos os contêineres do cluster."

build:
	@echo "📦 Construindo a imagem Docker '$(IMAGE_NAME):$(IMAGE_TAG)'..."
	@docker build -t $(IMAGE_NAME):$(IMAGE_TAG) .

master:
	@echo "🚀 Iniciando Spark Master..."
	@docker run -d --name $(MASTER_CONTAINER_NAME) -p 8080:8080 -p 7077:7077 -v "$(shell pwd)":/opt/spark/work-dir $(IMAGE_NAME):$(IMAGE_TAG) /opt/spark/bin/spark-class org.apache.spark.deploy.master.Master
	@echo "👀 Interface Web: http://localhost:8080 | IP do Master: $(HOST_IP)"

master-and-slave: master
	@echo "⚙️  Iniciando um Slave local conectado ao Master..."
	@docker run -d --name $(SLAVE_CONTAINER_NAME)-local $(IMAGE_NAME):$(IMAGE_TAG) /opt/spark/bin/spark-class org.apache.spark.deploy.worker.Worker spark://$(HOST_IP):7077
	@echo "✅ Master e Slave local iniciados. Verifique a UI."

slave:
ifeq ($(MASTER_IP),)
	$(error "Erro: MASTER_IP não foi definido. Use: make slave MASTER_IP=<ip_do_master>")
endif
	@echo "⚙️  Iniciando Spark Slave e conectando ao master em $(MASTER_IP)..."
	@docker run -d --name $(SLAVE_CONTAINER_NAME)-$(shell date +%s) $(IMAGE_NAME):$(IMAGE_TAG) /opt/spark/bin/spark-class org.apache.spark.deploy.worker.Worker spark://$(MASTER_IP):7077
	@echo "✅ Slave iniciado."

benchmark-single:
	@echo "🧪 Executando benchmark em MODO ISOLADO (local[*])..."
	@docker exec $(MASTER_CONTAINER_NAME) /opt/spark/bin/spark-submit \
		--master local[*] \
		/opt/spark/work-dir/app/subset_sum_spark.py
	@echo "🎉 Benchmark em modo isolado concluído."

benchmark-cluster:
	@echo "🧪 Executando benchmark no CLUSTER COMPLETO..."
	@docker exec $(MASTER_CONTAINER_NAME) /opt/spark/bin/spark-submit \
		--master spark://$(HOST_IP):7077 \
		/opt/spark/work-dir/app/subset_sum_spark.py
	@echo "🎉 Benchmark no cluster concluído."

clean:
	@echo "🧹 Parando e removendo contêineres..."
	-docker stop $(MASTER_CONTAINER_NAME)
	-docker rm $(MASTER_CONTAINER_NAME)
	-docker ps -a -q --filter "name=$(SLAVE_CONTAINER_NAME)" | xargs -r docker stop
	-docker ps -a -q --filter "name=$(SLAVE_CONTAINER_NAME)" | xargs -r docker rm
	@echo "✅ Limpeza concluída."