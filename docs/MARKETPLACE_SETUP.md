# Install and sync from GitHub / Инсталиране и синхронизиране от GitHub

Repository: https://github.com/spasimir-tsvetanov/ai-marketing-toolkit

## ChatGPT (eligible managed workspace)
1. Open https://admin.openai.com/ and select your workspace.
2. Open Plugins > Add > Import marketplace.
3. Source: https://github.com/spasimir-tsvetanov/ai-marketing-toolkit
4. Leave Path empty. Branch: main.
5. Authorize GitHub if prompted. Review the import and choose installation policies.
6. Keep automatic daily sync enabled. Main-branch updates are imported automatically on the next sync. New plugins become available subject to workspace policy. Use manual sync if available.

If you do not have Import marketplace, use the ZIP downloads on the package page. A ZIP import is a separate copy and does not synchronize.

## Claude Code
```
/plugin marketplace add spasimir-tsvetanov/ai-marketing-toolkit
/plugin install keyword-strategy-assistant@ai-marketing-toolkit
```
Open /plugin > Marketplaces, select ai-marketing-toolkit and enable auto-update. Run /reload-plugins after updates or restart the session. Use Update marketplace for an immediate refresh. New plugins can be installed from the marketplace.

## Български
- В ChatGPT (при налична администраторска функция) отворете Admin Console > Plugins > Add > Import marketplace. В Source поставете URL адреса на хранилището. Path остава празно, Branch е main. Разрешете GitHub достъп при нужда и включете автоматичната ежедневна синхронизация.
- В Claude Code изпълнете двете команди по-горе. В /plugin > Marketplaces включете auto-update за ai-marketing-toolkit.
- При липса на такава функция използвайте ZIP пакета или учебния комплект без инсталация. ZIP копията не се синхронизират автоматично.

The marketplace contains one plugin at present. Additional skill packages can be added to both marketplace manifests over time. Changes should be tested and the plugin versions incremented in both package manifests. No separate server is needed to distribute skills through a marketplace. The optional MCP catalogue is a separate component.

Official documentation:
- https://help.openai.com/en/articles/20001504-importing-and-syncing-plugin-marketplaces-from-github
- https://developers.openai.com/plugins/build/plugins
- https://code.claude.com/docs/en/plugins/install
