# Leia antes de mexer: é a skill .claude/skills/postagens/SKILL.md (cópia abaixo)

# Painel de postagens DUDE'S

Este repositório tem **só** o painel de postagens. Mais de uma pessoa (e mais de um chat do Claude) mexe nele, então a regra é: **puxar antes, registrar depois, subir sempre**.

- Página no ar: o link da Vercel no `README.md` (sobe sozinho a cada push na branch `main`).
- Fonte da verdade: `dados.json`. A página (`index.html`) só lê esse arquivo.
- Histórico: `LOG.md` (o mais novo em cima). Toda alteração entra lá com data, hora, quem e o quê.

## Antes de qualquer coisa
1. `git pull --rebase` na pasta do repositório.
2. Leia as primeiras entradas do `LOG.md` para saber o que mudou desde a última vez. Se o pedido for "o que mudou?", responda a partir do `LOG.md` (e do `git log`), com data e hora.

## Para mudar o painel
1. Edite o `dados.json` (regras abaixo e no campo `_como_editar` dentro dele).
2. Rode o registro:
   ```bash
   python3 registrar.py --quem "<Nome> (Claude)" --o-que "<frase curta do que foi feito>"
   ```
   Ele compara com o último commit, escreve a lista de mudanças no topo do `LOG.md` e atualiza "atualizado" e "atualizado_por" no `dados.json`.
3. Suba:
   ```bash
   git add -A && git commit -m "<mesma frase>" && git push
   ```
   Se o push for recusado porque alguém subiu antes: `git pull --rebase`, confira se o `dados.json` ficou certo (sem marcas de conflito, JSON válido), rode o `registrar.py` de novo se precisar e suba.
4. Confira no link da Vercel depois de ~1 minuto.

Nunca edite sem registrar no LOG e nunca deixe alteração sem subir: a outra pessoa só vê o que está no GitHub.

## Capa obrigatória (CEO 17/12)
Todo episódio que já tem vídeo TEM que ter capa no cartão (`img`). O último passo de toda série é fazer a capa. Cartão sem `img` só enquanto o vídeo não existe.

## Quando mudar de etapa
- Episódio gerado (primeira versão pronta) → etapa 1 `criado`.
- O CEO pediu o primeiro ajuste ou melhoria → etapa 2 `analise` (e continua nela enquanto houver lapidação).
- O CEO aprovou e marcou dia e hora → etapa 3 `prontos` com `agenda`. Pronto para postar = agendado (não existe aba Agendado, regra 16/12). Aprovado sem agenda fica em `analise` até agendar.
- Postou → etapa 4 `postadas`.

## Regras do dados.json
- `itens`: um cartão por item. Campos:
  - `secao`: as 4 etapas, em ordem: `criado` (1 · já foi gerado, mas ninguém revisou nem pediu ajuste; ex.: "faça o episódio 3" e o vídeo saiu) → `analise` (2 · revisando e lapidando: o CEO já pediu ajuste ou melhoria) → `prontos` (3 · aprovado, com agenda) → `postadas` (4 · já no Instagram).
  - `estado` (selo do cartão): `criado` | `producao` | `renderizando` | `refazer` | `analise` (vídeo pronto, revisar) | `pronto` | `play` | `postado`.
  - `serie` (maiúsculas, igual ao nome em `contas`), `parte` (P1, EP06…), `titulo`, `cor` (#RRGGBB), `img` (miniatura 9:16 em `img/`, ~360 px de largura, JPG), `nota` (opcional).
  - `agenda` (prontos): `"AAAA-MM-DDTHH:MM"`. Horários padrão: 12h, 17h, 19h.
  - `postado` (postadas): `"AAAA-MM-DD"`; `postadoAprox: true` se a data é aproximada.
  - `eps` (postadas): lista `{parte, titulo, insta, dudes}`. É o que aparece no botão **+** de todos os cartões da série naquela conta.
  - `conta` (opcional): `lucas` ou `duardo`. Só quando a série está nas duas contas com andamento diferente (ex.: PLANTÃO: @duardo.odu na P14, @lucas.inmotions na P3).
- `contas`: em qual Instagram cada série sai (`lucas` = @lucas.inmotions, `duardo` = @duardo.odu). Série nova: acrescente aqui.
- `responsaveis`: quem posta a série (aparece no cartão).
- Ao postar: mova o item de `prontos` para `postadas` (estado `postado`, data em `postado`), marque o episódio em `eps` e apague o cartão antigo daquela série e conta em `postadas`.
- Uma série tem no máximo um cartão em `postadas` por conta (o do último episódio postado).

## Local (só no Mac do estúdio)
`python3 servidor.py` abre em http://127.0.0.1:5420 com play do vídeo e botão Finder (usa o campo `video`, caminho do SSD). Online esses botões não aparecem.

## Painel AO VIVO (regra do CEO 16/12)
Toda sessão atualiza o cartão do episódio no painel a CADA troca de etapa, para o CEO ver em tempo real o que está acontecendo:
`python3 /Volumes/PortableSSD/Animation/SISTEMA/PAINEL-DE-POSTAGENS/status.py "<SÉRIE>" <PARTE> <etapa> "<frase curta>"`
Etapas: roteiro · vozes · codigo (cena 3D) · som · doublecheck · renderizando · capa · esperando (diga o quê) · criado/analise (entregou; limpa a linha ao vivo).
Ao entregar: `... analise "" --video <mp4>` (ou `criado` se for a 1ª versão). Nunca deixar o cartão dizendo "renderizando" depois que acabou.

## DUDE'S Play 1 h antes (16/12)
@lucas.inmotions publica 5 min antes do horário (evita colisão com @duardo): agendado 12h sai 11:55; o @duardo.odu sai no horário. Os dois publicadores rodam a cada 5 min.

Todo episódio agendado no Instagram entra também no Play 1 hora antes: item em `/Volumes/PortableSSD/Animation/SISTEMA/CONEXAO-META/play-fila.json` (o launchd `play_publicar.py` publica sozinho).
