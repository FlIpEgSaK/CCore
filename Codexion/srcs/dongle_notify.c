/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   dongle_notify.c                                    :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil                               +#+  +:+       +#+            */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/16 14:51:00 by fida-sil          #+#    #+#             */
/*   Updated: 2026/11/16 14:51:00 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"

void	wake_dongles(t_sim *sim)
{
	if (sim->coder_count != 1)
		return ;
	pthread_mutex_lock(&sim->dongles[0].mutex);
	pthread_cond_broadcast(&sim->dongles[0].cond);
	pthread_mutex_unlock(&sim->dongles[0].mutex);
}

void	lock_all_dongles(t_sim *sim)
{
	int	index;

	index = 0;
	while (index < sim->coder_count)
		pthread_mutex_lock(&sim->dongles[index++].mutex);
}

void	unlock_all_dongles(t_sim *sim)
{
	int	index;

	index = sim->coder_count;
	while (index > 0)
		pthread_mutex_unlock(&sim->dongles[--index].mutex);
}
