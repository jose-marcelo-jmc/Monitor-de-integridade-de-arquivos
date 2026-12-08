# Monitor de Integridade de Arquivos (FIM)

Ferramenta de linha de comando em Python para **monitoramento de integridade de arquivos (FIM, *File Integrity Monitoring*)**, um controle comum em segurança da informação. Ela calcula o hash **SHA-256** dos arquivos de uma pasta, registra o resultado em uma baseline e, nas verificações seguintes, aponta o que foi criado, modificado ou apagado.

## Onde isso se aplica

Verificar a integridade de arquivos é uma prática básica em três áreas de tecnologia:

- **Segurança da informação:** detectar criação, alteração ou exclusão não autorizada de arquivos, que pode indicar malware, invasão ou erro operacional.
- **Governança de TI:** manter um registro com data e hora das mudanças, que apoia auditorias e o controle de mudanças. Frameworks como ISO/IEC 27001 e PCI DSS tratam de detecção de alterações e registro de eventos.
- **Redes e infraestrutura:** vigiar pastas de servidores, compartilhamentos de rede e backups de configuração de equipamentos, onde uma alteração inesperada precisa ser percebida.

## O que ela detecta

- Novos arquivos e novas pastas
- Arquivos modificados (mesmo que o nome e o tamanho continuem iguais)
- Arquivos e pastas apagados

Cada alerta é exibido no terminal e gravado em um arquivo de log com data e hora.

## Ferramentas

- Python 3 (somente biblioteca padrão, sem dependências externas)
- Hash criptográfico SHA-256 (`hashlib`)
- Percorrimento de diretórios (`os.walk`, `pathlib`)
- Interface de linha de comando (`argparse`)
- Persistência em JSON
- Código de saída para integração com scripts e agendadores de tarefas

## Requisitos

- Python 3.8

## Como usar

**1. Informe a pasta que será monitorada**

Abra o `monitor_de_integridade.py` e edite a constante no topo do arquivo:

```python
DIRETORIO_MONITORADO = r"C:\caminho\da\pasta\monitorada"
```

Se preferir, passe o caminho direto no comando com `-d` (exemplo abaixo).

**2. Crie a baseline (estado de referência)**

```
python monitor_de_integridade.py init
```

Esse comando lê a pasta, calcula o SHA-256 de cada arquivo e salva tudo em `baseline.json`.

**3. Verifique a integridade**

```
python monitor_de_integridade.py check
```

Se nada mudou, aparece `Nenhuma alteração detectada.` Caso contrário, os alertas são listados e gravados em `alertas.log`.

**4. Recrie a baseline após mudanças esperadas**

A baseline representa o estado considerado correto. Depois de uma mudança que você fez de propósito, rode `init` novamente para que ela passe a refletir o novo estado. Enquanto isso não for feito, o `check` continua apontando as mesmas alterações em relação à baseline anterior.

### Exemplo de saída

```
$ python monitor_de_integridade.py check
[ALERTA] Nova pasta criada: Pasta 2
[ALERTA] Novo arquivo criado: relatorio.txt
[ALERTA] Arquivo modificado: Documento.docx
[ALERTA] Arquivo apagado: Documento de Texto.txt

4 alteração(ões) detectada(s).
```

Conteúdo do `alertas.log`:

```
[2026-12-07 10:01:01] [ALERTA] Nova pasta criada: Pasta 2
[2026-12-07 10:01:01] [ALERTA] Novo arquivo criado: relatorio.txt
[2026-12-07 10:01:01] [ALERTA] Arquivo modificado: Documento.docx
[2026-12-07 10:01:01] [ALERTA] Arquivo apagado: Documento de Texto.txt
```

### Opções

| Opção | Descrição | Padrão |
|---|---|---|
| `init` / `check` | Cria a baseline ou verifica a pasta | `check` |
| `-d`, `--dir` | Pasta monitorada | constante `DIRETORIO_MONITORADO` |
| `-b`, `--baseline` | Arquivo da baseline | `baseline.json` |

Exemplo com opções:

```
python monitor_de_integridade.py init -d "C:\Documentos" -b baseline.json
```

### Códigos de saída

| Código | Significado |
|---|---|
| `0` | Nenhuma alteração |
| `1` | Erro (baseline ou pasta não encontrada) |
| `2` | Alterações detectadas |

## Como funciona

1. **`init`**: percorre a pasta e, para cada arquivo, calcula o SHA-256. O resultado, junto com a lista de pastas, é salvo em `baseline.json`.
2. **`check`**: faz a mesma leitura da pasta e compara com a baseline.
3. **Comparação**:
   - caminho que não está na baseline: criado
   - caminho com hash diferente: modificado
   - caminho que está na baseline e não existe mais: apagado
4. **Resultado**: cada diferença vira um alerta, exibido no terminal e gravado no log com data e hora.

Detalhes de implementação:

- Os arquivos são lidos em blocos de 64 KiB, então arquivos grandes não ocupam muita memória.
- O hash identifica qualquer mudança no conteúdo, mesmo que a data de modificação seja alterada.
- Arquivos temporários do Office (`~$...`) e os próprios arquivos de baseline e log são ignorados.
- Arquivos que não podem ser lidos geram um aviso e a verificação continua.

### Formato da baseline

```json
{
    "arquivos": {
        "Documento de Texto.txt": "c71c7759eb0dee28c8c6f2caf5f12c300790418670932d8341b39750f9a8d99e",
        "Documento.docx": "9d084e750c4fe4dacbda9a85f12038d6e498137efce4e51bc81d428552d3b959"
    },
    "pastas": [
        "Pasta 1"
    ]
}
```

## Estrutura do projeto

```
.
├── monitor_de_integridade.py   # programa principal
├── baseline.json               # gerado pelo comando init
├── alertas.log                 # gerado pelo comando check
└── README.md
```

## Autor

**Seu Nome**
[LinkedIn](https://www.linkedin.com/in/SEU-PERFIL) | [GitHub](https://github.com/SEU-USUARIO)
