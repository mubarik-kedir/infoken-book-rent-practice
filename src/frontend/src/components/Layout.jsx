export default function Layout({ children }) {
  return (
    <div className="layout">
      <header className="layout-header">
        <h1 className="layout-title">INFOKEN Book Rent</h1>
      </header>
      <main className="layout-main">{children}</main>
    </div>
  );
}
