/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   thread_control.c                                   :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil                               +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/16 14:51:00 by fida-sil          #+#    #+#             */
/*   Updated: 2026/11/16 14:51:00 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"

static void	stop_simulation(t_sim *sim)
{
	pthread_mutex_lock(&sim->stop_mutex);
	sim->stop = true;
	pthread_mutex_unlock(&sim->stop_mutex);
	wake_dongles(sim);
}

static int	join_threads(t_sim *sim)
{
	int	index;
	int	result;

	index = 0;
	result = 1;
	while (index < sim->threads_started)
	{
		if (pthread_join(sim->coders[index].thread, NULL))
		{
			report_error("Error: coder thread join failed\n");
			result = 0;
		}
		index++;
	}
	if (sim->monitor_started && pthread_join(sim->monitor_thread, NULL))
		return (report_error("Error: monitor thread join failed\n"), 0);
	return (result);
}

static int	start_coders(t_sim *sim)
{
	int		index;

	index = 0;
	while (index < sim->coder_count)
	{
		if (pthread_create(&sim->coders[index].thread, NULL, coder_routine,
				&sim->coders[index]))
		{
			report_error("Error: coder thread creation failed\n");
			return (0);
		}
		sim->threads_started++;
		index++;
	}
	return (1);
}

int	run_simulation(t_sim *sim)
{
	long	now;
	int		index;

	now = now_ms();
	if (now < 0)
		return (report_error("Error: clock_gettime failed\n"), 1);
	sim->start_ms = now;
	index = 0;
	while (index < sim->coder_count)
		sim->coders[index++].last_compile_start = now;
	if (pthread_create(&sim->monitor_thread, NULL, monitor_routine, sim))
		return (report_error("Error: monitor thread creation failed\n"), 1);
	sim->monitor_started = true;
	if (!start_coders(sim))
	{
		stop_simulation(sim);
		join_threads(sim);
		return (1);
	}
	if (!join_threads(sim))
		return (1);
	return (0);
}
