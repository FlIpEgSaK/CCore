/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   init.c                                             :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil                               +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/16 14:51:00 by fida-sil          #+#    #+#             */
/*   Updated: 2026/11/16 14:51:00 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"
#include <stdlib.h>
#include <string.h>

static int	init_global_mutexes(t_sim *sim)
{
	if (pthread_mutex_init(&sim->stop_mutex, NULL))
		return (0);
	sim->stop_mutex_ready = 1;
	if (pthread_mutex_init(&sim->log_mutex, NULL))
		return (0);
	sim->log_mutex_ready = 1;
	return (1);
}

static int	init_one_dongle(t_dongle *dongle, int capacity)
{
	if (pthread_mutex_init(&dongle->mutex, NULL))
		return (0);
	if (pthread_cond_init(&dongle->cond, NULL))
		return (pthread_mutex_destroy(&dongle->mutex), 0);
	dongle->wait_queue.capacity = capacity;
	dongle->wait_queue.items = malloc(sizeof(t_req) * capacity);
	if (!dongle->wait_queue.items)
		return (pthread_cond_destroy(&dongle->cond),
			pthread_mutex_destroy(&dongle->mutex), 0);
	return (1);
}

static int	init_dongles(t_sim *sim)
{
	int	index;

	if ((size_t)sim->coder_count > (size_t)-1 / sizeof(t_dongle))
		return (0);
	sim->dongles = malloc(sizeof(t_dongle) * sim->coder_count);
	if (!sim->dongles)
		return (0);
	memset(sim->dongles, 0, sizeof(t_dongle) * sim->coder_count);
	index = 0;
	while (index < sim->coder_count)
	{
		if (!init_one_dongle(&sim->dongles[index], sim->coder_count))
			return (0);
		sim->dongles_ready++;
		index++;
	}
	return (1);
}

static int	init_coders(t_sim *sim)
{
	t_coder	*coder;
	int		index;

	if ((size_t)sim->coder_count > (size_t)-1 / sizeof(t_coder))
		return (0);
	sim->coders = malloc(sizeof(t_coder) * sim->coder_count);
	if (!sim->coders)
		return (0);
	memset(sim->coders, 0, sizeof(t_coder) * sim->coder_count);
	index = 0;
	while (index < sim->coder_count)
	{
		coder = &sim->coders[index];
		coder->sim = sim;
		coder->id = index;
		coder->left_id = index;
		coder->right_id = (index + 1) % sim->coder_count;
		if (pthread_mutex_init(&coder->state_mutex, NULL))
			return (0);
		sim->coders_ready++;
		index++;
	}
	return (1);
}

int	init_sim(t_sim *sim)
{
	if (!init_global_mutexes(sim))
		return (0);
	if (!init_dongles(sim))
		return (0);
	if (!init_coders(sim))
		return (0);
	return (1);
}
