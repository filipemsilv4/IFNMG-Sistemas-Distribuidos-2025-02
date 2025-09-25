# Cluster Spark com Docker

## 📋 Pré-requisitos

- Docker instalado e funcionando (recomendo Docker Desktop pq é mais fácil)
- Make instalado (já vem Linux/macOS, caso use Windows não use Windows)

## 🚀 Como usar

### 1. Construir a imagem Docker

```bash
make build
```

Este comando constrói a imagem Docker do Spark com todas as dependências q precisa.

### 2. Iniciar o Spark Master (pra quem for o Master)

```bash
make master
```

- Inicia o contêiner do Spark Master
- Interface web disponível em: http://localhost:8080
- Para descobrir o IP do master: `docker inspect spark-master | grep IPAddress`
- Desative o firewall

### 3. Conectar Workers (Slaves)

```bash
make slave MASTER_IP=<ip_do_master>
```

**Exemplo:**
```bash
make slave MASTER_IP=172.17.0.2
```

- O Makefile já supõe porta 7077, lembre-se de desativar o firewall

⚠️ **IMPORTANTE:** O `MASTER_IP` é obrigatório e deve ser o IP real do contêiner master.

### 4. Executar aplicação de teste

```bash
make run-test MASTER_IP=<ip_do_master>
```

**Exemplo:**
```bash
make run-test MASTER_IP=172.17.0.2
```

Este comando executa o script `app/app.py` no cluster Spark.

### 5. Limpeza

```bash
make clean
```

Para e remove todos os contêineres (master e slaves).

## 🔧 Comandos disponíveis

| Comando | Descrição |
|---------|-----------|
| `make build` | Constrói a imagem Docker do Spark |
| `make master` | Inicia o contêiner do Spark Master |
| `make slave MASTER_IP=<ip>` | Inicia um Spark Slave (IP obrigatório) |
| `make run-test MASTER_IP=<ip>` | Executa o script de teste (IP obrigatório) |
| `make clean` | Para e remove todos os contêineres |
| `make help` | Mostra esta lista de comandos |

## 📊 Monitoramento

- **Interface Web do Master:** http://localhost:8080
- **Verificar workers conectados:** Acesse a interface web e vá em "Workers"
- **Logs do master:** `docker logs spark-master`
- **Logs dos slaves:** `docker logs <nome_do_slave>`

## 🔍 Descobrindo o IP do Master

Após iniciar o master, use um destes comandos para descobrir o IP:

```bash
# Método 1: Inspect do Docker
docker inspect spark-master | grep IPAddress

# Método 2: Network do Docker
docker network ls
docker network inspect bridge | grep -A 5 spark-master
```

## 🏗️ Arquitetura

```
┌─────────────────┐    ┌─────────────────┐
│   Spark Master  │    │   Spark Slave   │
│   (Port 8080)   │◄──►│   (Worker)      │
│   (Port 7077)   │    │                 │
└─────────────────┘    └─────────────────┘
         │
         ▼
┌─────────────────┐
│   Aplicação     │
└─────────────────┘
```
