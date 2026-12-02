/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   monitor.c                                          :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil                               +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/16 14:51:00 by fida-sil          #+#    #+#             */
/*   Updated: 2026/11/16 14:51:00 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"
#include <unistd.h>

int	sim_stopped(t_sim *sim)
{
	int	stopped;

	pthread_mutex_lock(&sim->stop_mutex);
	stopped = sim->stop;
	pthread_mutex_unlock(&sim->stop_mutex);
	return (stopped);
}

static int	all_done(t_sim *sim)
{
	int	index;
	int	done;

	index = 0;
	done = 1;
	while (index < sim->coder_count)
	{
		pthread_mutex_lock(&sim->coders[index].state_mutex);
		if (sim->coders[index].compile_count < sim->required_compiles)
			done = 0;
		pthread_mutex_unlock(&sim->coders[index].state_mutex);
		index++;
	}
	return (done);
}

static int	find_burnout(t_sim *sim)
{
	long	now;
	int		index;

	now = now_ms();
	if (now < 0)
		return (-1);
	index = 0;
	while (index < sim->coder_count)
	{
		pthread_mutex_lock(&sim->coders[index].state_mutex);
		if (!sim->coders[index].finished && now
			- sim->coders[index].last_compile_start >= sim->time_to_burnout)
			return (pthread_mutex_unlock(&sim->coders[index].state_mutex),
				index + 1);
		pthread_mutex_unlock(&sim->coders[index].state_mutex);
		index++;
	}
	return (0);
}

static void	stop_monitor(t_sim *sim)
{
	pthread_mutex_lock(&sim->stop_mutex);
	sim->stop = true;
	pthread_mutex_unlock(&sim->stop_mutex);
	wake_dongles(sim);
}

void	*monitor_routine(void *arg)
{
	t_sim	*sim;
	int		coder_id;

	sim = arg;
	while (!sim_stopped(sim))
	{
		coder_id = find_burnout(sim);
		if (coder_id > 0)
			return (log_burnout(sim, coder_id), wake_dongles(sim), NULL);
		if (coder_id < 0)
			return (report_error("Error: clock_gettime failed\n"),
				stop_monitor(sim), NULL);
		if (all_done(sim))
			return (stop_monitor(sim), NULL);
		usleep(1000);
	}
	return (NULL);
}
