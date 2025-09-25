# configs
IMAGE_NAME := meu-spark-cluster
IMAGE_TAG  := latest
MASTER_CONTAINER_NAME := spark-master
SLAVE_CONTAINER_NAME  := spark-slave

# comandos
.PHONY: build master slave run-test clean help

help:
	@echo "Comandos disponíveis:"
	@echo "  make build          -> Constrói a imagem Docker do Spark."
	@echo "  make master         -> Inicia o contêiner do Spark Master."
	@echo "  make slave          -> Inicia um Spark Slave. OBRIGATÓRIO: make slave MASTER_IP=192.168.1.10"
	@echo "  make run-test       -> Executa o script de teste no cluster. OBRIGATÓRIO: make run-test MASTER_IP=192.168.1.10"
	@echo "  make clean          -> Para e remove os contêineres master e slave."

build:
	@echo "📦 Construindo a imagem Docker '$(IMAGE_NAME):$(IMAGE_TAG)'..."
	@docker build -t $(IMAGE_NAME):$(IMAGE_TAG) .
	@echo "✅ Imagem construída com sucesso!"

master:
	@echo "🚀 Iniciando Spark Master..."
	@docker run -d \
		--name $(MASTER_CONTAINER_NAME) \
		-p 8080:8080 \
		-p 7077:7077 \
		$(IMAGE_NAME):$(IMAGE_TAG) \
		/opt/spark/bin/spark-class org.apache.spark.deploy.master.Master
	@echo "✅ Spark Master iniciado."
	@echo "👀 Interface Web disponível em: http://localhost:8080"
	@echo "🔥 Descubra o IP do master com: docker inspect spark-master | grep IPAddress"

slave:
ifeq ($(MASTER_IP),)
	$(error "Erro: MASTER_IP não foi definido. Use: make slave MASTER_IP=<ip_do_master>")
endif
	@echo "⚙️  Iniciando Spark Slave e conectando ao master em $(MASTER_IP)..."
	@docker run -d \
		--name $(SLAVE_CONTAINER_NAME)-$(shell date +%s) \
		$(IMAGE_NAME):$(IMAGE_TAG) \
		/opt/spark/bin/spark-class org.apache.spark.deploy.worker.Worker \
		spark://$(MASTER_IP):7077
	@echo "✅ Slave iniciado. Verifique a interface web do master para confirmar a conexão."

run-test:
ifeq ($(MASTER_IP),)
	$(error "Erro: MASTER_IP não foi definido. Use: make run-test MASTER_IP=<ip_do_master>")
endif
	@echo "🧪 Submetendo a aplicação de teste para o master em $(MASTER_IP)..."
	@docker exec $(MASTER_CONTAINER_NAME) /opt/spark/bin/spark-submit \
		--master spark://$(MASTER_IP):7077 \
		/opt/spark/work-dir/app/wordcount.py
	@echo "🎉 Teste concluído."

clean:
	@echo "🧹 Parando e removendo contêineres..."
	@docker stop $(MASTER_CONTAINER_NAME) >/dev/null 2>&1 || true
	@docker rm $(MASTER_CONTAINER_NAME) >/dev/null 2>&1 || true
	@docker ps -a | grep $(SLAVE_CONTAINER_NAME) | awk '{print $$1}' | xargs -I {} docker stop {} >/dev/null 2>&1 || true
	@docker ps -a | grep $(SLAVE_CONTAINER_NAME) | awk '{print $$1}' | xargs -I {} docker rm {} >/dev/null 2>&1 || true
	@echo "✅ Limpeza concluída."
