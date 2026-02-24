# Diagrama de Classes UML - Gerenciador de Campanhas WhatsApp

Este documento contém o diagrama de classes UML para o sistema multi-tenant de gerenciamento de campanhas de marketing via WhatsApp.

## Visão Geral da Arquitetura do Sistema

```mermaid
classDiagram
    %% --- RELAÇÕES ---
    Company "1" --> "*" User : emprega
    Company "1" --> "*" Customer : possui
    Company "1" --> "*" Campaign : cria
    Campaign "1" --> "*" CampaignLog : gera
    Customer "1" --> "*" CampaignLog : recebe
    
    %% Injeção de Dependência
    CampaignService ..> IStorageService : usa
    CampaignService ..> WhatsAppClient : usa

    %% --- ENUMS ---
    class CampaignStatus {
        <<enumeracao>>
        RASCUNHO
        AGENDADA
        PROCESSANDO
        CONCLUIDA
        FALHOU
    }

    class LogStatus {
        <<enumeracao>>
        ENVIADA
        ENTREGUE
        LIDA
        FALHOU
    }

    %% --- DOMÍNIO / MODELS (Banco de Dados) ---
    class Company {
        +UUID id
        +String nome
        +String cnae_fiscal
        +String whatsapp_business_id
        +String api_token
        +String phone_number_id
        +DateTime criado_em
    }

    class User {
        +UUID id
        +UUID company_id
        +String email
        +String password_hash
        +String funcao
        +fazer_login()
        +alterar_senha()
    }

    class Customer {
        +UUID id
        +UUID company_id
        +String nome
        +String numero_telefone
        +String cnae_principal
        +String segmento
        +List~String~ tags
        +DateTime criado_em
    }

    class Campaign {
        +UUID id
        +UUID company_id
        +String nome
        +CampaignStatus status
        +String nome_template
        +JSON variaveis_template
        +String url_midia
        +DateTime agendado_para
        +List~String~ tags_alvo
        +List~String~ cnaes_alvo
        +calcular_alcance()
    }

    class CampaignLog {
        +UUID id
        +UUID campaign_id
        +UUID customer_id
        +String meta_message_id
        +LogStatus status
        +String mensagem_erro
        +DateTime atualizado_em
    }

    %% --- SERVIÇOS & INTEGRAÇÕES ---
    
    class WhatsAppClient {
        -String url_api
        -String token
        +enviar_template(telefone, template, midia)
        +validar_telefone(telefone)
    }

    class CampaignService {
        +criar_campanha(dados, arquivo)
        +processar_fila(campaign_id)
        +tratar_webhook(dados_evento)
    }

    %% Padrão Strategy para Uploads
    class IStorageService {
        <<Interface>>
        +fazer_upload_arquivo(bytes_arquivo, nome_arquivo) String
    }

    class AzureStorageService {
        -String string_conexao
        -String nome_container
        +fazer_upload_arquivo(arquivo, nome)
    }

    class LocalStorageService {
        -String pasta_upload
        +fazer_upload_arquivo(arquivo, nome)
    }

    IStorageService <|-- AzureStorageService : implementa
    IStorageService <|-- LocalStorageService : implementa
```

## Componentes Principais

### Entidades Centrais
- **Company (Empresa)**: Entidade raiz multi-tenant contendo credenciais da API do WhatsApp
- **User (Usuário)**: Funcionários da empresa com acesso baseado em funções
- **Customer (Cliente)**: Contatos alvo para campanhas de marketing
- **Campaign (Campanha)**: Configurações e execução de campanhas de marketing
- **CampaignLog (Log de Campanha)**: Rastreamento de entrega de mensagens individuais

### Serviços
- **CampaignService**: Lógica de negócio principal para gerenciamento de campanhas
- **WhatsAppClient**: Integração com a API Cloud do Meta WhatsApp
- **IStorageService**: Padrão Strategy para armazenamento de arquivos (Azure/Local)

### Enumerações
- **CampaignStatus**: Estados do ciclo de vida da campanha
- **LogStatus**: Estados de entrega de mensagens