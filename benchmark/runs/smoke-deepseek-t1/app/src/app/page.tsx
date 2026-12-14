import BankApp from './bank-app';

export default function Page() {
  return (
    <main className="page">
      <header className="page-header">
        <h1>Bank</h1>
        <p>Create accounts, move money, and check balances.</p>
      </header>
      <BankApp />
    </main>
  );
}
