import { useState, useEffect } from 'react';
import type { Conversation, ConversationSummary } from '../types';
import {
  listConversations,
  createConversation,
  deleteConversation,
  updateConversationTitle,
  getConversation,
} from '../api/research';
import './ConversationHistory.css';

interface ConversationHistoryProps {
  onSelectConversation: (conversation: Conversation) => void;
  onNewChat: () => void;
  currentConversationId?: string;
}

export function ConversationHistory({
  onSelectConversation,
  onNewChat,
  currentConversationId,
}: ConversationHistoryProps) {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [editingTitle, setEditingTitle] = useState('');

  useEffect(() => {
    loadConversations();
  }, []);

  async function loadConversations() {
    setLoading(true);
    setError(null);
    try {
      const { conversations: convs } = await listConversations(50, 0);
      setConversations(convs);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load conversations');
      console.error('Error loading conversations:', err);
    } finally {
      setLoading(false);
    }
  }

  async function handleNewChat() {
    try {
      const newConv = await createConversation('New Research');
      setConversations([newConv, ...conversations]);
      // Auto-select the newly created conversation
      onSelectConversation(newConv);
      onNewChat();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to create conversation');
    }
  }

  async function handleSelectConversation(conversationId: string) {
    try {
      const conversation = await getConversation(conversationId);
      onSelectConversation(conversation);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load conversation');
    }
  }

  async function handleDeleteConversation(e: React.MouseEvent, conversationId: string) {
    e.stopPropagation();
    if (confirm('Are you sure you want to delete this conversation?')) {
      try {
        await deleteConversation(conversationId);
        setConversations(conversations.filter((c) => c.id !== conversationId));
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to delete conversation');
      }
    }
  }

  async function handleUpdateTitle(conversationId: string) {
    if (!editingTitle.trim()) return;

    try {
      const updated = await updateConversationTitle(conversationId, editingTitle);
      setConversations(
        conversations.map((c) => (c.id === conversationId ? updated : c))
      );
      setEditingId(null);
      setEditingTitle('');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to update title');
    }
  }

  function formatDate(dateStr: string): string {
    const date = new Date(dateStr);
    const now = new Date();
    const diffMs = now.getTime() - date.getTime();
    const diffMins = Math.floor(diffMs / 60000);
    const diffHours = Math.floor(diffMs / 3600000);
    const diffDays = Math.floor(diffMs / 86400000);

    if (diffMins < 60) return `${diffMins}m ago`;
    if (diffHours < 24) return `${diffHours}h ago`;
    if (diffDays < 7) return `${diffDays}d ago`;
    return date.toLocaleDateString();
  }

  return (
    <div className="conversation-history">
      <div className="history-header">
        <h2>History</h2>
        <button className="new-chat-btn" onClick={handleNewChat} title="Start a new conversation">
          <span>+</span> New Chat
        </button>
      </div>

      {error && <div className="error-message">{error}</div>}

      {loading ? (
        <div className="loading">Loading conversations...</div>
      ) : conversations.length === 0 ? (
        <div className="empty-state">
          <p>No conversations yet</p>
          <p className="text-muted">Start a new chat to begin</p>
        </div>
      ) : (
        <div className="conversations-list">
          {conversations.map((conv) => (
            <div
              key={conv.id}
              className={`conversation-item ${
                currentConversationId === conv.id ? 'active' : ''
              }`}
              onClick={() => handleSelectConversation(conv.id)}
            >
              {editingId === conv.id ? (
                <input
                  autoFocus
                  type="text"
                  className="edit-input"
                  value={editingTitle}
                  onChange={(e) => setEditingTitle(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter') {
                      handleUpdateTitle(conv.id);
                    } else if (e.key === 'Escape') {
                      setEditingId(null);
                    }
                  }}
                  onClick={(e) => e.stopPropagation()}
                />
              ) : (
                <>
                  <div className="conv-content">
                    <div className="conv-title">{conv.title}</div>
                    <div className="conv-meta">
                      {conv.items.length} item{conv.items.length !== 1 ? 's' : ''} •{' '}
                      {formatDate(conv.updated_at)}
                    </div>
                  </div>
                  <div className="conv-actions">
                    <button
                      className="action-btn edit-btn"
                      onClick={(e) => {
                        e.stopPropagation();
                        setEditingId(conv.id);
                        setEditingTitle(conv.title);
                      }}
                      title="Rename conversation"
                    >
                      ✎
                    </button>
                    <button
                      className="action-btn delete-btn"
                      onClick={(e) => handleDeleteConversation(e, conv.id)}
                      title="Delete conversation"
                    >
                      ✕
                    </button>
                  </div>
                </>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
