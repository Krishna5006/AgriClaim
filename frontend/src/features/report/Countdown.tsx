import React, { useState, useEffect } from 'react';

interface DeadlineData {
  incident_id: number;
  incident_date: string;
  deadline: string;
  current_time: string;
  hours_remaining: number;
  status: 'pending' | 'warning' | 'overdue';
  is_overdue: boolean;
  message: string;
}

interface CountdownProps {
  incidentId: number;
}

export const Countdown: React.FC<CountdownProps> = ({ incidentId }) => {
  const [deadline, setDeadline] = useState<DeadlineData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [currentTime, setCurrentTime] = useState(new Date());

  // Fetch deadline data
  useEffect(() => {
    const fetchDeadline = async () => {
      try {
        setLoading(true);
        const response = await fetch(`/api/incidents/${incidentId}/deadline`);
        
        if (!response.ok) {
          throw new Error('Failed to fetch deadline information');
        }
        
        const data = await response.json();
        setDeadline(data);
        setError(null);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Unknown error');
      } finally {
        setLoading(false);
      }
    };

    fetchDeadline();
  }, [incidentId]);

  // Update current time every second for live countdown
  useEffect(() => {
    const timer = setInterval(() => {
      setCurrentTime(new Date());
    }, 1000);

    return () => clearInterval(timer);
  }, []);

  // Calculate live time remaining
  const calculateTimeRemaining = (): {
    hours: number;
    minutes: number;
    seconds: number;
    isOverdue: boolean;
  } => {
    if (!deadline) return { hours: 0, minutes: 0, seconds: 0, isOverdue: false };

    const deadlineDate = new Date(deadline.deadline);
    const diff = deadlineDate.getTime() - currentTime.getTime();
    const isOverdue = diff < 0;
    const absDiff = Math.abs(diff);

    const hours = Math.floor(absDiff / (1000 * 60 * 60));
    const minutes = Math.floor((absDiff % (1000 * 60 * 60)) / (1000 * 60));
    const seconds = Math.floor((absDiff % (1000 * 60)) / 1000);

    return { hours, minutes, seconds, isOverdue };
  };

  const getStatusColor = (status: string): string => {
    switch (status) {
      case 'pending':
        return 'bg-green-100 border-green-400 text-green-800';
      case 'warning':
        return 'bg-yellow-100 border-yellow-400 text-yellow-800';
      case 'overdue':
        return 'bg-red-100 border-red-400 text-red-800';
      default:
        return 'bg-gray-100 border-gray-400 text-gray-800';
    }
  };

  const getStatusIcon = (status: string): string => {
    switch (status) {
      case 'pending':
        return '✓';
      case 'warning':
        return '⚠️';
      case 'overdue':
        return '❌';
      default:
        return 'ℹ️';
    }
  };

  if (loading) {
    return (
      <div className="bg-white rounded-lg shadow-md p-6 animate-pulse">
        <div className="h-4 bg-gray-200 rounded w-1/3 mb-4"></div>
        <div className="h-8 bg-gray-200 rounded w-2/3 mb-2"></div>
        <div className="h-4 bg-gray-200 rounded w-full"></div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-400 rounded-lg p-6">
        <p className="text-red-800 font-medium">⚠️ Error loading deadline</p>
        <p className="text-red-600 text-sm mt-1">{error}</p>
      </div>
    );
  }

  if (!deadline) return null;

  const timeRemaining = calculateTimeRemaining();
  const statusColor = getStatusColor(deadline.status);
  const statusIcon = getStatusIcon(deadline.status);

  return (
    <div className={`rounded-lg border-2 p-6 ${statusColor}`}>
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold flex items-center gap-2">
          {statusIcon} PMFBY 72-Hour Deadline
        </h3>
        <span className="text-xs font-medium uppercase tracking-wide">
          {deadline.status}
        </span>
      </div>

      {/* Countdown Display */}
      <div className="mb-4">
        {!timeRemaining.isOverdue ? (
          <div className="flex items-center gap-2">
            <div className="text-center">
              <div className="text-3xl font-bold font-mono">
                {String(timeRemaining.hours).padStart(2, '0')}
              </div>
              <div className="text-xs uppercase">Hours</div>
            </div>
            <div className="text-2xl font-bold">:</div>
            <div className="text-center">
              <div className="text-3xl font-bold font-mono">
                {String(timeRemaining.minutes).padStart(2, '0')}
              </div>
              <div className="text-xs uppercase">Minutes</div>
            </div>
            <div className="text-2xl font-bold">:</div>
            <div className="text-center">
              <div className="text-3xl font-bold font-mono">
                {String(timeRemaining.seconds).padStart(2, '0')}
              </div>
              <div className="text-xs uppercase">Seconds</div>
            </div>
          </div>
        ) : (
          <div className="text-center">
            <div className="text-2xl font-bold">
              Overdue by {timeRemaining.hours}h {timeRemaining.minutes}m
            </div>
          </div>
        )}
      </div>

      {/* Message */}
      <p className="text-sm font-medium mb-3">{deadline.message}</p>

      {/* Details */}
      <div className="text-xs space-y-1 opacity-80">
        <div className="flex justify-between">
          <span>Incident Date:</span>
          <span className="font-mono">
            {new Date(deadline.incident_date).toLocaleString()}
          </span>
        </div>
        <div className="flex justify-between">
          <span>Deadline:</span>
          <span className="font-mono">
            {new Date(deadline.deadline).toLocaleString()}
          </span>
        </div>
      </div>

      {/* Action Reminder */}
      {!timeRemaining.isOverdue && (
        <div className="mt-4 pt-4 border-t border-current border-opacity-20">
          <p className="text-xs font-medium">
            📋 Complete all evidence checklist items before the deadline
          </p>
        </div>
      )}

      {timeRemaining.isOverdue && (
        <div className="mt-4 pt-4 border-t border-current border-opacity-20">
          <p className="text-xs font-medium">
            📞 Contact your insurance company: {' '}
            <a href="tel:1800-180-1551" className="underline">
              1800-180-1551 (PMFBY Helpline)
            </a>
          </p>
        </div>
      )}
    </div>
  );
};

export default Countdown;
