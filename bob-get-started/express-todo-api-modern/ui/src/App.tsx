import { useState, useEffect } from 'react';

interface Todo {
  id: string;
  title: string;
  completed: boolean;
  createdAt: string;
}

export default function App() {
  const [todos, setTodos] = useState<Todo[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetch('/api/todos')
      .then((r) => r.json())
      .then((data: Todo[]) => {
        setTodos(data);
        setLoading(false);
      })
      .catch(() => {
        setError('Failed to load todos.');
        setLoading(false);
      });
  }, []);

  async function addTodo(e: React.FormEvent) {
    e.preventDefault();
    const title = input.trim();
    if (!title) return;
    const res = await fetch('/api/todos', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title }),
    });
    if (res.ok) {
      const created: Todo = await res.json();
      setTodos((prev) => [...prev, created]);
      setInput('');
    }
  }

  async function toggleTodo(todo: Todo) {
    const res = await fetch(`/api/todos/${todo.id}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ completed: !todo.completed }),
    });
    if (res.ok) {
      const updated: Todo = await res.json();
      setTodos((prev) => prev.map((t) => (t.id === updated.id ? updated : t)));
    }
  }

  return (
    <div style={styles.container}>
      <h1 style={styles.heading}>Todo App</h1>

      <form onSubmit={addTodo} style={styles.form}>
        <input
          style={styles.input}
          type="text"
          placeholder="What needs to be done?"
          value={input}
          onChange={(e) => setInput(e.target.value)}
        />
        <button style={styles.button} type="submit">
          Add
        </button>
      </form>

      {loading && <p style={styles.muted}>Loading…</p>}
      {error && <p style={styles.errorText}>{error}</p>}

      {!loading && !error && todos.length === 0 && (
        <p style={styles.muted}>No todos yet. Add one above.</p>
      )}

      <ul style={styles.list}>
        {todos.map((todo) => (
          <li key={todo.id} style={styles.item}>
            <input
              type="checkbox"
              checked={todo.completed}
              onChange={() => toggleTodo(todo)}
              style={styles.checkbox}
            />
            <span style={todo.completed ? styles.completed : styles.title}>
              {todo.title}
            </span>
          </li>
        ))}
      </ul>
    </div>
  );
}

const styles: Record<string, React.CSSProperties> = {
  container: {
    maxWidth: 560,
    margin: '48px auto',
    padding: '0 16px',
    fontFamily: '-apple-system, "Segoe UI", system-ui, sans-serif',
    color: '#1f2328',
  },
  heading: {
    fontSize: 28,
    fontWeight: 700,
    marginBottom: 24,
  },
  form: {
    display: 'flex',
    gap: 8,
    marginBottom: 24,
  },
  input: {
    flex: 1,
    padding: '8px 12px',
    fontSize: 15,
    border: '1px solid #d0d7de',
    borderRadius: 6,
    outline: 'none',
  },
  button: {
    padding: '8px 16px',
    fontSize: 15,
    background: '#3b82d4',
    color: '#fff',
    border: 'none',
    borderRadius: 6,
    cursor: 'pointer',
  },
  list: {
    listStyle: 'none',
    padding: 0,
    margin: 0,
  },
  item: {
    display: 'flex',
    alignItems: 'center',
    gap: 10,
    padding: '10px 0',
    borderBottom: '1px solid #f0f0f0',
  },
  checkbox: {
    width: 16,
    height: 16,
    cursor: 'pointer',
  },
  title: {
    fontSize: 15,
  },
  completed: {
    fontSize: 15,
    textDecoration: 'line-through',
    color: '#57606a',
  },
  muted: {
    color: '#57606a',
    fontSize: 14,
  },
  errorText: {
    color: '#cf222e',
    fontSize: 14,
  },
};
