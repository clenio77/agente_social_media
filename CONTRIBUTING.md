# 🤝 Guia de Contribuição

Obrigado por considerar contribuir com o Agent Social Media Bot!

## 📋 Como Contribuir

### Reportar Bugs

1. Verifique se o bug já não foi reportado nas [Issues](https://github.com/seu-usuario/agent_social_media/issues)
2. Crie uma nova issue com:
   - Descrição clara do problema
   - Passos para reproduzir
   - Comportamento esperado vs atual
   - Logs relevantes (sem informações sensíveis)
   - Versão do Python e sistema operacional

### Sugerir Funcionalidades

1. Verifique se a funcionalidade já não foi sugerida
2. Crie uma issue com:
   - Descrição detalhada da funcionalidade
   - Casos de uso
   - Benefícios esperados
   - Exemplos de uso

### Enviar Pull Requests

1. **Fork** o repositório
2. **Crie uma branch** para sua feature (`git checkout -b feature/MinhaFeature`)
3. **Commit** suas mudanças (`git commit -m 'Adiciona MinhaFeature'`)
4. **Push** para a branch (`git push origin feature/MinhaFeature`)
5. Abra um **Pull Request**

## 📝 Padrões de Código

### Python

- Use **PEP 8** como guia de estilo
- Máximo de 100 caracteres por linha
- Use type hints quando possível
- Documente funções e classes com docstrings
- Use `logger` ao invés de `print()`

### Commits

- Use mensagens descritivas
- Formato: `tipo: descrição breve`
- Tipos: `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`

**Exemplos:**
```
feat: adiciona comando /nova_feature
fix: corrige erro ao processar imagens
docs: atualiza README com novas funcionalidades
```

### Estrutura de Arquivos

- Um arquivo por classe/funcionalidade principal
- Nomes descritivos em snake_case
- Organize imports: stdlib, third-party, local

## 🧪 Testes

Antes de enviar um PR:

1. Teste localmente todas as funcionalidades afetadas
2. Verifique se não quebrou funcionalidades existentes
3. Teste casos de erro
4. Verifique logs

## 📚 Documentação

- Atualize README.md se necessário
- Adicione docstrings em novas funções
- Documente mudanças significativas

## 🔒 Segurança

- **NUNCA** commite arquivos `.env`
- **NUNCA** commite tokens ou chaves de API
- Remova informações sensíveis de logs
- Valide todas as entradas do usuário

## ✅ Checklist antes de PR

- [ ] Código segue padrões PEP 8
- [ ] Funcionalidade testada localmente
- [ ] Documentação atualizada
- [ ] Sem informações sensíveis no código
- [ ] Commits descritivos
- [ ] README atualizado se necessário

## 🎯 Áreas que Precisam de Contribuição

- Testes unitários
- Documentação de APIs
- Tradução para outros idiomas
- Otimizações de performance
- Novas funcionalidades

---

Obrigado por contribuir! 🎉

