// Resolver: backend makra. Działa na serwerach Atlassiana, nie w przeglądarce.

// Klasa, która łączy frontend makra z funkcjami backendu.
import Resolver from '@forge/resolver';
// api: wywołania REST API Atlassiana; route: bezpieczne budowanie adresu zapytania.
import api, { route } from '@forge/api';

// Tworzy obiekt, w którym rejestrujemy funkcje dostępne dla frontendu.
const resolver = new Resolver();

// Rejestruje funkcję; frontend uruchamia ją przez invoke('getDeployedCount').
resolver.define('getDeployedCount', async () => {
    // Zapytanie JQL: zgłoszenia z projektu RPS w statusie Deployed.
    const jql = 'project = RPS AND status = Deployed';
    // Wysyła zapytanie do Jiry z uprawnieniami osoby, która ogląda stronę.
    const res = await api.asUser().requestJira(
        // Adres wyszukiwarki Jiry: samo pole summary, najwyżej 100 zgłoszeń.
        route`/rest/api/3/search/jql?jql=${jql}&fields=summary&maxResults=100`
    );
    // Gdy Jira zwróci błąd (np. 401, 403), przerywa i przekazuje jego kod.
    if (!res.ok) throw new Error(`Jira: HTTP ${res.status}`);
    // Zamienia odpowiedź JSON na obiekt JavaScript.
    const data = await res.json();
    // count: liczba zgłoszeń; more: true, gdy są kolejne strony wyników (ponad limit).
    return { count: data.issues.length, more: Boolean(data.nextPageToken) };
});

// Udostępnia funkcje platformie Forge; manifest.yml wskazuje na ten handler.
export const handler = resolver.getDefinitions();
