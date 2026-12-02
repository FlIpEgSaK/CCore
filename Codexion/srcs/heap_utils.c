/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   heap_utils.c                                       :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil                               +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/16 14:51:00 by fida-sil          #+#    #+#             */
/*   Updated: 2026/11/16 14:51:00 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"

static void	heap_up(t_heap *heap, int index, t_sched_type policy)
{
	int		parent;
	t_req	tmp;

	while (index > 0 && is_higher_priority(heap->items[index],
			heap->items[(index - 1) / 2], policy))
	{
		parent = (index - 1) / 2;
		tmp = heap->items[index];
		heap->items[index] = heap->items[parent];
		heap->items[parent] = tmp;
		index = parent;
	}
}

static void	heap_down(t_heap *heap, int index, t_sched_type policy)
{
	int		child;
	t_req	tmp;

	while (index * 2 + 1 < heap->size)
	{
		child = index * 2 + 1;
		if (child + 1 < heap->size && is_higher_priority(
				heap->items[child + 1], heap->items[child], policy))
			child++;
		if (is_higher_priority(heap->items[index], heap->items[child], policy))
			break ;
		tmp = heap->items[index];
		heap->items[index] = heap->items[child];
		heap->items[child] = tmp;
		index = child;
	}
}

void	heap_repair(t_heap *heap, int index, t_sched_type policy)
{
	if (index > 0 && is_higher_priority(heap->items[index],
			heap->items[(index - 1) / 2], policy))
		heap_up(heap, index, policy);
	else
		heap_down(heap, index, policy);
}
