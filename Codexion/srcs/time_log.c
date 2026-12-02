/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   time_log.c                                         :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil                               +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/16 14:51:00 by fida-sil          #+#    #+#             */
/*   Updated: 2026/11/16 14:51:00 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"
#include <unistd.h>

long	now_ms(void)
{
	struct timespec	now;

	if (clock_gettime(CLOCK_REALTIME, &now))
		return (-1);
	return (now.tv_sec * 1000 + now.tv_nsec / 1000000);
}

int	smart_sleep(t_sim *sim, long duration_ms)
{
	long	start;
	long	now;

	start = now_ms();
	while (!sim_stopped(sim))
	{
		now = now_ms();
		if (start < 0 || now < 0)
			return (report_error("Error: clock_gettime failed\n"), 0);
		if (now - start >= duration_ms)
			return (1);
		if (usleep(500))
			return (report_error("Error: usleep failed\n"), 0);
	}
	return (0);
}

int	log_state(t_sim *sim, int id, const char *msg)
{
	long	timestamp;

	pthread_mutex_lock(&sim->log_mutex);
	pthread_mutex_lock(&sim->stop_mutex);
	if (sim->stop)
		return (pthread_mutex_unlock(&sim->stop_mutex),
			pthread_mutex_unlock(&sim->log_mutex), 0);
	timestamp = now_ms();
	if (timestamp < 0 || !write_log_line(timestamp - sim->start_ms, id, msg))
	{
		pthread_mutex_unlock(&sim->stop_mutex);
		pthread_mutex_unlock(&sim->log_mutex);
		report_error("Error: unable to write log line\n");
		return (0);
	}
	pthread_mutex_unlock(&sim->stop_mutex);
	pthread_mutex_unlock(&sim->log_mutex);
	return (1);
}

int	log_dongle_pair(t_sim *sim, int id)
{
	long	timestamp;

	pthread_mutex_lock(&sim->log_mutex);
	pthread_mutex_lock(&sim->stop_mutex);
	if (sim->stop)
		return (pthread_mutex_unlock(&sim->stop_mutex),
			pthread_mutex_unlock(&sim->log_mutex), 0);
	timestamp = now_ms();
	if (timestamp < 0 || !write_log_line(timestamp - sim->start_ms,
			id, "has taken a dongle"))
		return (pthread_mutex_unlock(&sim->stop_mutex),
			pthread_mutex_unlock(&sim->log_mutex), 0);
	timestamp = now_ms();
	if (timestamp < 0 || !write_log_line(timestamp - sim->start_ms,
			id, "has taken a dongle"))
		return (pthread_mutex_unlock(&sim->stop_mutex),
			pthread_mutex_unlock(&sim->log_mutex), 0);
	pthread_mutex_unlock(&sim->stop_mutex);
	pthread_mutex_unlock(&sim->log_mutex);
	return (1);
}

void	log_burnout(t_sim *sim, int id)
{
	long	timestamp;

	pthread_mutex_lock(&sim->log_mutex);
	pthread_mutex_lock(&sim->stop_mutex);
	sim->stop = true;
	timestamp = now_ms();
	if (timestamp < 0 || !write_log_line(timestamp - sim->start_ms,
			id, "burned out"))
		report_error("Error: unable to write burnout log\n");
	pthread_mutex_unlock(&sim->stop_mutex);
	pthread_mutex_unlock(&sim->log_mutex);
}
