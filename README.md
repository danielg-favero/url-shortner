# Encurtador de URL

Exercício para praticar e entender Arquitetura de Sistemas

## Requisitos Funcionais

1. Dado uma URL longa, a aplicação deve retornar uma URL curta
2. Dado uma URL curta, a aplicação deve redicionar a URL original

### Endpoints

1. `POST /api/shorten` => Encurtar uma URL
2. `GET /api/:shortcode` => Buscar URL longa com base na URL curta

## Requisitos não Funcionais

1. O sistema deve suportar 100 milhões de URLs geradas por dia
2. O tamanho da URL curta deve ser o mais curto possível
3. Somente números (0-9) e caracteres (a-z, A-Z) são permitidos
4. Para cada 1 operação de gravação no banco, haverá 10 operações de leitura
5. O comprimento médio das URLs armazenadas são de 100 bytes
6. URLs devem ser armazenadas pelo período mínimo de 10 anos
7. O sistema deve ter alta disponibilidade

### Calculo de estimativas

- **Operações de gravação**: 100 milhões de URLs
```math
1000000_{urls} / 24_{horas} / 60_{minutos} / 60_{segundos} = 1160 RPS
```

> RPS = Requisições por segundo

- **Operações de leitura**: 1 gravação = 10 leituras
```math
1160 RPS * 10_{leituras} = 11600 RPS
```

- **Tempo de armazenamento**: 10 anos
```math
1000000_{urls} * 365_{dias} * 10_{anos} = 3.65*10^9_{registros}
```

- **Capacidade de armazenamento**: 100 bytes por URL
```math
3.65*10^9_{registros} * 100_{bytes} = 36.5_{TB}
```

> Por meio dessas estimativas é escolhido o banco de dados da aplicação

### Calculo do hash
- 10 dígitos numéricos
- 26 letras minúsculas
- 26 letras maiúsculas
- Total: 62 caracteres (Base 62)

| n | Número máximo de URLs |
|----------|----------|
| $$1$$  | $$62^1 = 62$$  |
| $$2$$  | $$62^2 = 3.844$$  |
| $$3$$  | $$62^3 = 238.328$$  |
| $$4$$  | $$62^4 = 14.776.336$$  |
| $$5$$  | $$62^5 = 916.132.832$$  |
| $$6$$  | $$62^6 = 56.800.235.584$$  |
| $$7$$  | $$62^7 = 3.521.614.606.208$$  |
| $$8$$  | $$62^8 = 218.340.105.584.896$$  |

> $62^7$ é aproximadamente $3.65*10^9_{registros}$ calculado anteriormente

### Tabela do banco de dados

| shortcode | long_url | created_at |
|----------|----------|----------|
| zn9e10A  | https://google.com  | 2025-10-29T16:15:30.123Z  |

## Escolhendo função de hash

Aqui se encontram os desafios, pois há diversos algoritmos que podem fazer o hash
- Podem gerar mais caracteres que o necessário
- Podem gerar hashes muito longos
- Algoritmos de hash podem gerar hashes iguais, o que pode causar colisões
- Mesmos hashes interferem diretamente no Banco de Dados

Para o exemplo é preciso:
- Uma função de hash base62
- Não pode haver chance de colisão
- Deve ser difícil descobrir qual a URL original

### Exemplo de função hash em python

```python
import base62

number = 11157

encoded_number = base62.encode(number)
print("Base62: ", encoded_number) # "Base62: 2tx"

decoded_number = base62.decode(encoded_number)
print("Decimal: ", decoded_number) # "Decimal: 11157"
```

> O número pode será usado como entrada na codificaçao da base62 pode ser o índice da URL armazenada no banco de dados.

### Desenvolvimento da aplicação:

- DB: CassandraDB
- Backend: Python e Flask
- API: REST