# Cluster Spark com Docker para o Benchmark

## 📋 Pré-requisitos

- **Docker** instalado e funcionando (Docker Desktop é o mais fácil).
- **Make** instalado (já vem no Linux/macOS. Se você usa Windows, boa sorte, use o WSL2 pelo menos).

## 🚀 Como Rodar o Benchmark (O Passo a Passo)

Siga estes passos na ordem.

### Passo 1: Construir a Imagem (Todo mundo faz isso!) 📦

Cada membro do grupo precisa construir a imagem Docker localmente. Abra o terminal na pasta do projeto e rode:

```bash
make build
```

Isso cria a imagem com o Spark e nosso script de benchmark dentro. O Docker cuida de pegar a versão certa pra cada arquitetura (Apple Silicon/x86).

### Passo 2: Montar o Cluster (Master e Slaves) 🌐

#### Para quem for o Master (no nosso caso, o Mac):

Rode este comando. Ele já sobe o Master E um Slave na sua própria máquina.

```bash
make master-and-slave
```

- Ele vai iniciar o contêiner do Master e um do Slave.
- **O `Makefile` vai te mostrar o IP certinho pra compartilhar** (algo como `192.168.x.x`).
- A interface web do Spark vai estar em `http://localhost:8080`. Dá uma olhada lá pra ver se o seu slave local já apareceu.
- Lembre-se de checar o firewall se algo der errado

#### Para quem for Slave (os outros PCs):

Peguem o IP que o Master compartilhou e rodem o comando abaixo, substituindo `<ip_do_master>`.

```bash
make slave MASTER_IP=<ip_do_master>
```

**Exemplo:**
```bash
make slave MASTER_IP=192.168.1.42
```

O Master pode ir atualizando a página em `http://localhost:8080` para ver os workers aparecendo.

### Passo 3: Executar os Testes (Só o Master faz isso) 🧪

#### Teste 1: Máquina Isolada

Este comando roda o benchmark ignorando o cluster. Ele usa só o poder de processamento da máquina master, simulando um ambiente sem distribuição.

```bash
make benchmark-single
```

#### Teste 2: Cluster Completo

Este comando roda o mesmo benchmark, mas agora distribuindo o trabalho entre TODOS os workers conectados.

```bash
make benchmark-cluster
```

### Passo 4: Limpar Tudo 🧹

Quando terminarem os testes, cada um roda este comando para parar e remover os contêineres do seu PC.

```bash
make clean
```

## 🔧 Comandos do Makefile

| Comando | Descrição |
|-----------------------|-----------------------------------------------------------------------|
| `make build` | Constrói a imagem Docker com nosso app. |
| `make master` | Inicia SÓ o contêiner do Spark Master (sem slave local). |
| `make master-and-slave` | **Recomendado para o master:** Inicia o Master E um Slave na mesma máquina. |
| `make slave MASTER_IP=<ip>` | Inicia um Spark Slave e conecta no IP do master. |
| `make benchmark-single` | Roda o benchmark em modo "isolado" (`local[*]`) na máquina master. |
| `make benchmark-cluster`| Roda o benchmark distribuindo o trabalho no cluster. |
| `make clean` | Para e remove todos os contêineres do cluster. |
| `make help` | Mostra esta lista de comandos. |

## 🧙‍♂️ A Mágica do IP (Importante!)

**NÃO USE `docker inspect` PARA ACHAR O IP DO MASTER!**

O IP que o Docker cria internamente (tipo `172.17.0.2`) só funciona dentro daquela máquina. As outras máquinas na sua rede Wi-Fi não conseguem enxergar esse IP.

Nosso `Makefile` já resolve isso! Quando você roda `make master` ou `make master-and-slave`, ele detecta o **IP da sua rede local** (tipo `192.168.1.42`), que é o IP correto para os slaves se conectarem.

## 📊 Monitoramento

- **Interface Web do Master:** `http://localhost:8080` (só funciona na máquina do master).
- **Ver workers conectados:** Acesse a interface e veja a lista de "Workers".
- **Logs do master:** `docker logs spark-master`
- **Logs de um slave:** `docker logs <nome_do_container_slave>` (o nome é gerado aleatoriamente, use `docker ps` pra ver).
