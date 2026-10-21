import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { listNotifications, markAllNotificationsRead, markNotificationRead, type NotificationItem } from "../api/client";
import { useAuth } from "../auth/AuthContext";

export default function Dashboard() {
  const { user } = useAuth();
  const [items, setItems] = useState<NotificationItem[]>([]);
  const [error, setError] = useState("");

  async function load() {
    try {
      setItems(await listNotifications());
    } catch {
      setError("Could not load your task list.");
    }
  }

  useEffect(() => {
    load();
  }, []);

  const unread = items.filter((item) => !item.is_read).length;

  return (
    <section>
      <header className="page-header">
        <div>
          <p className="eyebrow">Welcome back</p>
          <h1>{user?.full_name}</h1>
          <p className="muted">Claim confirmations appear here as tasks after you sign in.</p>
        </div>
        <div className="header-actions">
          {unread ? <span className="badge">{unread} unread</span> : null}
          <button
            type="button"
            className="ghost"
            onClick={async () => {
              await markAllNotificationsRead();
              await load();
            }}
          >
            Mark all read
          </button>
        </div>
      </header>
      {error ? <p className="alert">{error}</p> : null}
      <div className="task-list">
        {items.length === 0 ? (
          <article className="empty">
            <h3>No claim tasks yet</h3>
            <p>Submit a claim and a confirmation message will show up here on your next visit.</p>
            <Link to="/claims/new" className="button-link">
              Submit a claim
            </Link>
          </article>
        ) : (
          items.map((item) => (
            <article key={item.id} className={item.is_read ? "task read" : "task"}>
              <div>
                <p className="eyebrow">{item.is_read ? "Completed" : "Action / confirmation"}</p>
                <h3>{item.title}</h3>
                <p>{item.message}</p>
                <small>{new Date(item.created_at).toLocaleString()}</small>
              </div>
              {!item.is_read ? (
                <button
                  type="button"
                  onClick={async () => {
                    await markNotificationRead(item.id);
                    await load();
                  }}
                >
                  Mark done
                </button>
              ) : null}
            </article>
          ))
        )}
      </div>
    </section>
  );
}
