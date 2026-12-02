/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   routine.c                                          :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil                               +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/16 14:51:00 by fida-sil          #+#    #+#             */
/*   Updated: 2026/11/16 14:51:00 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"

static int	acquire_pair(t_sim *sim, t_coder *coder, int *first, int *second)
{
	*first = coder->left_id;
	*second = coder->right_id;
	if (*first > *second)
	{
		*first = coder->right_id;
		*second = coder->left_id;
	}
	return (acquire_dongle_pair(sim, coder, *first, *second));
}

static void	wait_with_one_dongle(t_sim *sim, t_coder *coder)
{
	t_dongle	*dongle;
	int			result;

	if (!acquire_dongle(sim, coder, coder->left_id))
		return ;
	dongle = &sim->dongles[coder->left_id];
	while (!sim_stopped(sim))
	{
		pthread_mutex_lock(&dongle->mutex);
		if (!sim_stopped(sim))
		{
			result = pthread_cond_wait(&dongle->cond, &dongle->mutex);
			if (result)
			{
				report_error("Error: single-coder wait failed\n");
				pthread_mutex_unlock(&dongle->mutex);
				break ;
			}
		}
		pthread_mutex_unlock(&dongle->mutex);
	}
	release_dongle(sim, coder->left_id);
}

static int	coder_cycle(t_sim *sim, t_coder *coder)
{
	int	first;
	int	second;
	int	done;

	if (!acquire_pair(sim, coder, &first, &second))
		return (0);
	if (!start_compile(sim, coder))
		return (release_dongle(sim, second), release_dongle(sim, first), 0);
	done = smart_sleep(sim, sim->time_to_compile);
	release_dongle(sim, second);
	release_dongle(sim, first);
	if (!done || sim_stopped(sim))
		return (0);
	done = record_compile(sim, coder);
	return (coder_after_compile(sim, coder, done));
}

void	*coder_routine(void *arg)
{
	t_coder	*coder;
	t_sim	*sim;

	coder = arg;
	sim = coder->sim;
	if (sim->coder_count == 1)
		return (wait_with_one_dongle(sim, coder), NULL);
	while (!sim_stopped(sim) && coder_cycle(sim, coder))
		;
	return (NULL);
}
