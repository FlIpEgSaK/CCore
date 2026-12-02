/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   cleanup.c                                          :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil                               +#+  +:+       +#+            */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/16 14:51:00 by fida-sil          #+#    #+#             */
/*   Updated: 2026/11/16 14:51:00 by fida-sil         ### ########.fr         */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"
#include <stdlib.h>

static void	destroy_dongles(t_sim *sim)
{
	int	index;

	index = 0;
	while (index < sim->dongles_ready)
	{
		free(sim->dongles[index].wait_queue.items);
		pthread_cond_destroy(&sim->dongles[index].cond);
		pthread_mutex_destroy(&sim->dongles[index].mutex);
		index++;
	}
	free(sim->dongles);
}

static void	destroy_coders(t_sim *sim)
{
	int	index;

	index = 0;
	while (index < sim->coders_ready)
		pthread_mutex_destroy(&sim->coders[index++].state_mutex);
	free(sim->coders);
}

void	cleanup_sim(t_sim *sim)
{
	destroy_coders(sim);
	destroy_dongles(sim);
	if (sim->log_mutex_ready)
		pthread_mutex_destroy(&sim->log_mutex);
	if (sim->stop_mutex_ready)
		pthread_mutex_destroy(&sim->stop_mutex);
}
