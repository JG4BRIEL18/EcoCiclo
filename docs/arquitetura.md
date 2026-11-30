# Arquitetura

O projeto segue MVT, com as regras de negócio concentradas na camada de service. O motivo dessa decisão está na [ADR 0001](adr/0001-mvt-com-camada-de-service.md).

## Apps

| App | Responsabilidade |
|---|---|
| `contas` | Usuário customizado, perfis (doador PF, doador PJ e cooperativa), endereço, cadastro, login e perfil |
| `cooperativas` | Busca e detalhe de cooperativas |
| `solicitacoes` | Solicitação de descarte, equipamentos, agendamento, reagendamento e cancelamento |
| `coletas` | Aceite de solicitações, rotas, confirmação da coleta e comprovante |

Cada app segue a mesma organização: `models.py`, `forms.py`, `services.py`, `views.py`, `urls.py`, `exceptions.py` e `tests.py`.

## Fluxo de uma requisição

```mermaid
flowchart LR
    Requisicao([Requisição]) --> URL
    URL --> View
    View -->|valida a entrada| Form
    View -->|chama| Service
    Service --> Model[Model / ORM]
    View -->|renderiza| Template
    View -->|redireciona| Redirect[Redirect]
    Template --> Resposta([Resposta])
    Redirect --> Resposta
```

## Views (`<app>/views.py`)

- Toda view é uma classe que herda diretamente de `django.views.View`.
- Implemente apenas os métodos HTTP necessários (`get`, `post`).
- Mixins de controle de acesso, como `LoginRequiredMixin`, são permitidos.
- Não use views baseadas em função nem generic views (`ListView`, `CreateView` etc.).
- A view só recebe a requisição, chama o service e retorna a resposta (template ou redirect).
- A view não contém regra de negócio nem acessa o ORM diretamente. Por isso, não usa `get_object_or_404`.
- `login()` e `logout()` são chamados na view, pois alteram a sessão HTTP e precisam de `request` ([ADR 0002](adr/0002-modelo-de-usuario-customizado.md)).

## Forms (`<app>/forms.py`)

- Validam o formato da entrada e renderizam os campos.
- A gravação é feita pelo service, sem `form.save()`.

## Services (`<app>/services.py`)

- Toda regra de negócio fica aqui, incluindo validações de negócio e consultas ao ORM.
- Services não recebem `request` nem retornam `HttpResponse`.
- Falhas são comunicadas por exceções de domínio (`<app>/exceptions.py`), que a view converte em respostas HTTP ou mensagens.

## Models (`<app>/models.py`)

- Definem campos, relacionamentos, restrições e índices, sem regra de negócio.

## Templates

- Cuidam apenas da apresentação, sem lógica de negócio.

## Admin

- O Admin não deve ignorar as regras dos services: suas ações chamam os services, e a escrita fica bloqueada nos models cujas regras dependem deles.

## Exemplos

Leitura:

```python
class SolicitacaoListView(LoginRequiredMixin, View):
    def get(self, request):
        form = SolicitacaoFiltroForm(request.GET or None)
        filtros = form.get_filtros() if form.is_valid() else {}
        solicitacoes = SolicitacaoService.listar_solicitacoes_doador(request.user, filtros)
        return render(request, "solicitacoes/lista.html", {"solicitacoes": solicitacoes, "form": form})
```

Alteração, com a exceção de domínio convertida em mensagem para o usuário:

```python
class SolicitacaoCancelarView(LoginRequiredMixin, View):
    def post(self, request, pk):
        try:
            SolicitacaoService.cancelar_solicitacao(solicitacao_id=pk, doador=request.user)
            messages.info(request, "Solicitação de descarte cancelada.")
        except (SolicitacaoNaoEncontrada, OperacaoNaoPermitida) as exc:
            messages.error(request, str(exc))
        return redirect("solicitacoes:detalhe", pk=pk)
```

A regra de negócio correspondente fica no service:

```python
class SolicitacaoService:
    @classmethod
    def cancelar_solicitacao(cls, solicitacao_id, doador):
        try:
            solicitacao = SolicitacaoDescarte.objects.get(pk=solicitacao_id, doador=doador)
        except SolicitacaoDescarte.DoesNotExist as exc:
            raise SolicitacaoNaoEncontrada("Solicitação não encontrada.") from exc

        if solicitacao.status in (StatusSolicitacao.COLETADA, StatusSolicitacao.CANCELADA):
            raise OperacaoNaoPermitida("Solicitações já coletadas ou canceladas não podem ser alteradas.")

        solicitacao.status = StatusSolicitacao.CANCELADA
        solicitacao.save(update_fields=["status", "updated_at"])
        return solicitacao
```
