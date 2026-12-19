// Frontend: to, co widać na stronie Confluence po wstawieniu makra.

// React: useState przechowuje dane, useEffect uruchamia kod po wyświetleniu.
import React, { useEffect, useState } from 'react';
// ForgeReconciler wyświetla makro; Heading, Stack i Text to gotowe elementy UI Kit.
import ForgeReconciler, { Heading, Stack, Text } from '@forge/react';
// invoke: wywołuje funkcję z resolvera (backendu).
import { invoke } from '@forge/bridge';

// Główny komponent makra.
const App = () => {
  // Dane z Jiry; null oznacza, że jeszcze się ładują.
  const [data, setData] = useState(null);
  // Treść błędu; null oznacza brak błędu.
  const [error, setError] = useState(null);

  // Po wyświetleniu makra pobiera liczbę zgłoszeń.
  useEffect(() => {
    // Sukces zapisuje wynik w data, a błąd jego treść w error.
    invoke('getDeployedCount').then(setData).catch((e) => setError(e.message));
    // Pusta lista [] oznacza: nie powtarzaj przy każdym odświeżeniu widoku.
  }, []);

  // Gdy wystąpił błąd, pokazuje jego treść.
  if (error) return <Text>Błąd: {error}</Text>;
  // Dopóki nie ma danych, pokazuje informację o ładowaniu.
  if (!data) return <Text>Ładowanie…</Text>;

  // Właściwy widget: nagłówek i liczba; "+" oznacza więcej niż jedną stronę wyników.
  return (
    <Stack space="space.100">
      <Heading as="h3">Release Status</Heading>
      <Text>Wdrożone zgłoszenia: {data.count}{data.more ? '+' : ''}</Text>
    </Stack>
  );
};

// Uruchamia makro; StrictMode pomaga wykrywać błędy podczas pracy nad kodem.
ForgeReconciler.render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
